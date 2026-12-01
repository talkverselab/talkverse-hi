import json,re,unicodedata,wordfreq,collections,csv
def norm(s):
    s=unicodedata.normalize('NFD',unicodedata.normalize('NFC',s)).replace('\u093C','')
    return unicodedata.normalize('NFC',s).replace('\u0901','\u0902')
H='/Users/talkverse/talkverse/hi/assets/data/freq/hi_words.csv'
cur=list(csv.DictReader(open(H,encoding='utf-8-sig')))
curw={r['word']:int(r['rank']) for r in cur}
common={norm(w) for w in wordfreq.top_n_list('hi',3000)}
d=json.load(open('lemma_counts4.json',encoding='utf-8')); up=d['upos']
C=collections.Counter(); P={}
for w,c in d['lemma']:
    k=re.sub(r'[^\u0900-\u0963\u0966-\u097F]','',w)
    if not k: continue
    p=up.get(w,[['X',0]])[0][0]
    if p=='PROPN' and k not in common and k not in curw: continue
    C[k]+=c; P.setdefault(k,p)
L=C.most_common(); tot=sum(C.values())
cum=0; marks={}; cov={}
for i,(w,c) in enumerate(L,1):
    cum+=c
    for t in (55,60,70,80):
        if t not in marks and cum/tot*100>=t: marks[t]=i
    if i in (1500,2000,2500): cov[i]=round(cum/tot*100,1)
print('tokens',tot,'types',len(L),marks,cov)
mism=[(w,curw[w],i) for i,(w,c) in enumerate(L,1) if w in curw and curw[w]<3000 and curw[w]!=i]
print('rank mismatches',len(mism),mism[:10])
need=[(i,w,c,P[w]) for i,(w,c) in enumerate(L[:2000],1) if w not in curw or curw[w]>=3000]
print(len(need))
json.dump({'L':L,'P':P},open('final_lemmas4.json','w',encoding='utf-8'),ensure_ascii=False)
open('need.tsv','w',encoding='utf-8').write('\n'.join(f'{i}\t{w}\t{c}\t{p}' for i,w,c,p in need))
