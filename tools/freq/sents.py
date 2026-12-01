import re,unicodedata,wordfreq,glob,sys
def norm(s):
    s=unicodedata.normalize('NFD',unicodedata.normalize('NFC',s)).replace('\u093C','')
    return unicodedata.normalize('NFC',s).replace('\u0901','\u0902').replace('\u200c','').replace('\u200d','')
vocab={norm(w) for w in wordfreq.top_n_list('hi',60000)}
DEV=re.compile(r'[\u0900-\u0963\u0966-\u097F]+')
best={}
for f in glob.glob(sys.argv[1] + '/*/*/*.xml'):  # 자막 XML 폴더(작품/판/파일) — 말뭉치 이름·위치는 저장소에 적지 않는다(CLAUDE.md §4)
    x=open(f,encoding='utf-8',errors='ignore').read()
    lines=[' '.join(norm(re.sub(r'<[^>]+>','',l)).replace('।',' ').replace('॥',' ').split()) for l in re.findall(r'<s id="\d+">(.*?)</s>',x,re.S)]
    lines=[l for l in lines if DEV.search(l)]
    ws=[w for l in lines for w in DEV.findall(l)]
    if len(ws)<500 or sum(w in vocab for w in ws)/len(ws)<0.85: continue
    wid=f.split('/')[-2]
    if wid not in best or len(ws)>best[wid][1]: best[wid]=(lines,len(ws))
with open('sents3.txt','w',encoding='utf-8') as out:
    for lines,_ in best.values(): out.write('\n'.join(lines)+'\n')
print('works',len(best),'tokens',sum(n for _,n in best.values()))
