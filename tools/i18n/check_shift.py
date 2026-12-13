"""뜻풀이 번역 줄 밀림 검사 — 데바나가리 낱말이 자기 줄 번역에는 없고 옆 줄 번역에 있으면 밀린 것. 쓰기: python3 tools/i18n/check_shift.py [-v]"""
import json,glob,re,sys
DEV=re.compile(r'[ऀ-ॿ]+')
L='en ja zh-Hant th id es pt de fr it nl ms vi fil km lo my uz kk mn zh-Hans ru tr pl hu el ar fa'.split()
for c in L:
    out=[]
    for f in sorted(glob.glob(f'data/i18n/content_tr/{c}/c*.json')):
        j=json.load(open(f)); ks=list(j); vs=[j[k] for k in ks]
        for i,(ko,v) in enumerate(zip(ks,vs)):
            if not isinstance(v,str) or not v: continue
            kd=set(DEV.findall(ko)); vd=set(DEV.findall(v))
            if kd and not (kd & vd):
                # 내 낱말이 옆 줄 번역에 있나
                for d in (-2,-1,1,2):
                    if 0<=i+d<len(ks) and kd & set(DEV.findall(vs[i+d] or '')) and not (kd & set(DEV.findall(ks[i+d]))):
                        out.append((f.split('/')[-1],i,d,ko,v)); break
    print(c,len(out))
    if '-v' in sys.argv:
        for o in out: print('   ',o[0],o[1],o[2],'|',o[3][:40],'=>',o[4][:55])
