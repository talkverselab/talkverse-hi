#!/usr/bin/python3
"""문장 조각 wav → 턴별 mp4(AAC) → R2 `audio/hi/<편>/<턴>_<m|f>.mp4` + D1 `audio_lines`(그 편의 줄을 지우고 다시 넣는다).
모든 턴에 남성판·여성판 두 파일·두 줄(본문 text(힌디어)·reading(빈 값)·rd(한글 독음)·ko(한국어 뜻) 포함). 두 판의 소리가 같아도 따로 올린다 — 구조를 단순하게.
조각마다 앞뒤 무음을 자르고 0.45초 넘는 쉼을 줄인 뒤 0.18초 간격으로 잇고 소리 크기를 맞춘다(-18 LUFS).
  python3 tools/tts/pack.py <wav폴더> <편id>... [--upload] [--no-db]   --no-db = R2 에만 올린다(시험 비교판은 사용자가 고른 판만 D1 에 넣는다)
  환경변수 TTS_POST=<1|2|3> = 음질 후처리, TTS_ENGINE=vox 와 함께면 48kHz 로 다루고 목록 줄에 engine·post 를 적는다
목록 = data/tts/audio_hi.json(리뷰 페이지용). 주소에는 ?v=<sha1 앞 8자리>(서버 캐시가 1년)."""
import atexit, shutil
import datetime, hashlib, json, os, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import ttslib as L
R = L.R
TRIM = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,'
        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
        'silenceremove=stop_periods=-1:stop_duration=0.25:stop_threshold=-40dB:stop_silence=0.12')
W = ['npx', '-y', 'wrangler@4.167.0']   # 고정 — 11-24 wrangler@4 가 npm 에 덜 올라온 4.168.0 을 골라 올리기 실패(tr 과 같게)
RATE, MAXT = L.V.get('rate', 13.0) * 0.75, 1.15   # 참고 음성 속도 중앙값의 0.75배 아래면 최대 1.15배로(DIALOGUE_AUDIO §5)
# 음질 후처리(인도네시아어·러시아어·아랍어·포르투갈어·터키어앱 pack.py 와 같은 단계): 저역 웅웅 제거 → 잡음 제거 → 치찰음 완화 → 거친 대역 낮춤 → 턴 안 크기 고르기. 뒤에 loudnorm.
# 환경변수 TTS_POST=<1|2|3> 로 켠다(없으면 후처리 없음). 12-11 사용자 「CPM 작업뒤에 무조건 후처리가 있어야」 → VoxCPM2 회화 음성은 2단계.
POSTS = {
    1: ('highpass=f=70,afftdn=nr=10:nf=-45,deesser=i=0.5:m=0.5:f=0.5:s=o,equalizer=f=6500:t=q:w=1.2:g=-2,'
        'acompressor=threshold=-22dB:ratio=2:attack=10:release=120:makeup=1,'),
    2: ('highpass=f=80,afftdn=nr=16:nf=-42:tn=1,deesser=i=0.7:m=0.6:f=0.45:s=o,equalizer=f=200:t=q:w=1:g=1.5,'
        'equalizer=f=3500:t=q:w=1.5:g=-2,equalizer=f=6500:t=q:w=1.2:g=-3,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=150:makeup=1.5,'),
    3: ('highpass=f=90,afftdn=nr=24:nf=-40:tn=1,deesser=i=0.85:m=0.7:f=0.4:s=o,equalizer=f=220:t=q:w=1:g=2,'
        'equalizer=f=3500:t=q:w=1.5:g=-3,equalizer=f=6500:t=q:w=1.2:g=-4,lowpass=f=10500,acompressor=threshold=-24dB:ratio=3:attack=8:release=150:makeup=2,'),
}
POST = int(os.environ.get('TTS_POST', 0)); VOX = os.environ.get('TTS_ENGINE') == 'vox'
SR = '48000' if POST and VOX else '24000'   # VoxCPM2 는 48kHz 로 나온다 — 후처리판은 내리지 않는다


def run(*a):
    subprocess.run(a, check=True, capture_output=True)


def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0)


def speed(o, text):
    """쉼을 줄인 조각이 목표보다 느리면 음높이를 유지한 채 빠르게 한다. 여섯 글자 미만은 그대로."""
    ch = len(re.sub(r'[^\u0900-\u097F]', '', text))
    d = dur(o)
    if ch < 6 or d <= 0 or ch / d >= RATE:
        return
    k = min(MAXT, RATE * d / ch)
    if k > 1.01:
        run('ffmpeg', '-y', '-i', o, '-af', f'atempo={k:.3f}', o + '.t.wav')
        os.replace(o + '.t.wav', o)


def build(wav, ep, num, tag, segs, out, tmp):
    parts = []
    n = len(segs)
    for i in range(n):
        o = f'{tmp}/{ep}_{num}_{i}_{tag}.wav'
        src = f'{wav}/{ep}/{num:02d}_{i}_{tag}.wav'
        run('ffmpeg', '-y', '-i', src, '-af', TRIM, '-ar', SR, '-ac', '1', o)
        if os.path.getsize(o) < 1000:            # 소리가 작아 무음 자르기에 전부 잘려 나간 조각(ffmpeg 는 0 을 돌려준다) → 자르지 않고 쓴다
            run('ffmpeg', '-y', '-i', src, '-ar', SR, '-ac', '1', o)
        speed(o, segs[i][1])
        parts.append(o)
    gap = f'{tmp}/gap{SR}.wav'
    if not os.path.exists(gap):
        run('ffmpeg', '-y', '-f', 'lavfi', '-i', f'anullsrc=r={SR}:cl=mono', '-t', '0.18', gap)
    lst = f'{tmp}/{ep}_{num}_{tag}.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for p in parts for x in (p, gap))[:-len(f"file '{gap}'\n")])
    j = f'{tmp}/{ep}_{num}_{tag}_j.wav'; run('ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', j)
    run('ffmpeg', '-y', '-i', j, '-af', POSTS.get(POST, '') + 'apad=pad_dur=0.12,loudnorm=I=-18:TP=-1.5:LRA=11,aresample=44100', '-ac', '1',
        '-c:a', 'aac', '-b:a', '80k', '-movflags', '+faststart', '-f', 'mp4', '-map_metadata', '-1', out)
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout)


def put(r):
    for k in range(5):
        x = subprocess.run(W + ['r2', 'object', 'put', f"talkverse-art/{r['key']}", '--file', r['f'], '--content-type', 'audio/mp4', '--remote'], cwd=R, capture_output=True, text=True)
        if x.returncode == 0:
            return None
        time.sleep(15 * (k + 1))   # R2 API 429(Too Many Requests) — 12-13 pt 첫 묶음 12편 중 8편이 바로 다시 해도 실패해서 쉬었다가 다시(pt 04db1a7)
    return r['key'] + ' ' + x.stderr[-200:]


def main():
    UP = '--upload' in sys.argv; DB = '--no-db' not in sys.argv; a = [x for x in sys.argv[1:] if x not in ('--upload', '--no-db')]; wav, eps = a[0], a[1:]
    tmp = tempfile.mkdtemp(); atexit.register(shutil.rmtree, tmp, True)   # 임시 폴더를 남기지 않는다(12-13 hi 2,183개 — pl·el 과 같게, 12-21)
    q = lambda s: "'" + s.replace("'", "''") + "'"
    mf = f'{R}/data/tts/audio_hi.json'
    for ep in eps:
        rows = []
        for t in L.turns(ep):
            for g in 'mf':
                x = t[g]; tag = 'c' if t['same'] else g; f = f"{tmp}/{ep}_{t['num']:02d}_{g}.mp4"
                d = build(wav, ep, t['num'], tag, x['segs'], f, tmp)
                rows.append(dict(turn=t['num'], voice=g, speaker=x['voice'], emotion='+'.join(dict.fromkeys(s[0] for s in x['segs'])), key=f"audio/hi/{ep}/{t['num']:02d}_{g}.mp4",
                                 sha1=hashlib.sha1(open(f, 'rb').read()).hexdigest(), ms=int(d * 1000), text=x['text'], reading=x['reading'], rd=x['rd'], ko=x['ko'], f=f))
        if UP:
            with ThreadPoolExecutor(4) as ex:
                err = [e for e in ex.map(put, rows) if e]
            if err:
                sys.exit('R2 실패 ' + ' | '.join(err[:3]))
            if DB:
                now = datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%d %H:%M:%S')
                sql = [f"DELETE FROM audio_lines WHERE lang='hi' AND episode='{ep}';"] + [
                    "INSERT INTO audio_lines (lang,episode,turn,voice,speaker,emotion,key,ms,sha1,text,reading,rd,ko,created_at) VALUES "
                    f"('hi','{ep}',{r['turn']},'{r['voice']}','{r['speaker']}','{r['emotion']}','{r['key']}',{r['ms']},'{r['sha1']}',{q(r['text'])},{q(r['reading'])},{q(r['rd'])},{q(r['ko'])},'{now}');" for r in rows]
                sf = f'{tmp}/{ep}.sql'; open(sf, 'w', encoding='utf-8').write('\n'.join(sql) + '\n')
                x = subprocess.run(W + ['d1', 'execute', 'talkverse-db', '--remote', '--file', sf, '-y'], cwd=R, capture_output=True, text=True)
                if x.returncode:
                    sys.exit('D1 실패 ' + ep + x.stderr[-400:] + x.stdout[-300:])
        M = json.load(open(mf, encoding='utf-8')) if os.path.exists(mf) else {}
        M[ep] = [{**{k: v for k, v in r.items() if k not in ('f', 'text', 'reading', 'rd', 'ko')}, **({'engine': 'vox', 'post': POST} if VOX else {})} for r in rows]   # VoxCPM2 판은 엔진·후처리 단계를 줄마다 적는다(12-11 사용자)
        json.dump(M, open(mf, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(ep, len(rows), '줄', sum(r['ms'] for r in rows) // 1000, '초', '올림' if UP else '안 올림', flush=True)


if __name__ == '__main__':
    main()
