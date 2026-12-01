import sys, json, collections, stanza
src, out, md = sys.argv[1], sys.argv[2], sys.argv[3]
P = {'मैं':['मुझे:को','मुझको:को','मैंने:ने','मुझसे:से','मुझमें:में','मुझपर:पर','मेरा:का','मेरी:का','मेरे:का'],
     'तुम':['तुम्हें:को','तुमको:को','तुमने:ने','तुमसे:से','तुममें:में','तुमपर:पर','तुम्हारा:का','तुम्हारी:का','तुम्हारे:का'],
     'तू':['तुझे:को','तुझको:को','तूने:ने','तुझसे:से','तुझमें:में','तेरा:का','तेरी:का','तेरे:का'],
     'हम':['हमें:को','हमको:को','हमने:ने','हमसे:से','हममें:में','हमपर:पर','हमारा:का','हमारी:का','हमारे:का'],
     'आप':['आपको:को','आपने:ने','आपसे:से','आपमें:में','आपपर:पर','आपका:का','आपकी:का','आपके:का'],
     'वह':['उसे:को','उसको:को','उसने:ने','उससे:से','उसमें:में','उसपर:पर','उसका:का','उसकी:का','उसके:का','उन्हें:को','उनको:को','उन्होंने:ने','उनसे:से','उनमें:में','उनपर:पर','उनका:का','उनकी:का','उनके:का'],
     'यह':['इसे:को','इसको:को','इसने:ने','इससे:से','इसमें:में','इसपर:पर','इसका:का','इसकी:का','इसके:का','इन्हें:को','इनको:को','इन्होंने:ने','इनसे:से','इनमें:में','इनपर:पर','इनका:का','इनकी:का','इनके:का'],
     'कौन':['किसे:को','किसको:को','किसने:ने','किससे:से','किसमें:में','किसका:का','किसकी:का','किसके:का','किन्हें:को','किन्होंने:ने'],
     'कोई':['किसीको:को','किसीने:ने','किसीसे:से','किसीका:का','किसीकी:का','किसीके:का']}
SPLIT = {}
for pron, xs in P.items():
    for x in xs:
        f, post = x.split(':'); SPLIT[f.replace('ँ','ं')] = (pron, post)
nlp = stanza.Pipeline('hi', processors='tokenize,pos,lemma', tokenize_no_ssplit=True, verbose=False, model_dir=md, use_gpu=False)
lines = [l.strip() for l in open(src, encoding='utf-8') if l.strip()]
lem = collections.Counter(); upos = collections.defaultdict(collections.Counter); forms_of = collections.defaultdict(collections.Counter); nsplit = collections.Counter()
for i in range(0, len(lines), 2000):
    doc = nlp('\n\n'.join(lines[i:i+2000]))
    for s in doc.sentences:
        for w in s.words:
            if not any('ऀ' <= ch <= 'ॿ' for ch in w.text): continue
            t = w.text.replace('ँ', 'ं')
            if t in SPLIT:
                pr, po = SPLIT[t]
                for L, u in ((pr, 'PRON'), (po, 'ADP')):
                    lem[L] += 1; upos[L][u] += 1; forms_of[L][t] += 1
                nsplit[t] += 1
                continue
            L = w.lemma or w.text
            lem[L] += 1; upos[L][w.upos] += 1; forms_of[L][w.text] += 1
    print(f'{min(i+2000,len(lines))}/{len(lines)}', flush=True)
json.dump({'lemma': lem.most_common(), 'upos': {k: v.most_common(2) for k, v in upos.items()},
           'forms': {k: v.most_common(6) for k, v in forms_of.items()}, 'split': nsplit.most_common()},
          open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print('done', sum(lem.values()), len(lem), 'split tokens', sum(nsplit.values()))
