"""받아쓰기 숫자 → 읽기 후보(12-21 문법 세션, id cefa0c9 qa.py 숫자 맞춤과 같은 방식). qa.py 가 받아쓰기의 숫자 덩어리를 읽기로 바꾼 판들 중 가장 가까운 것으로 견준다."""
import itertools, re
U = ('शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस '
     'तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास '
     'पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर '
     'सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी '
     'नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे').split()
assert len(U) == 100


def say(n):
    if n < 100:
        return U[n]
    out = []
    for v, w in ((10 ** 7, 'करोड़'), (10 ** 5, 'लाख'), (1000, 'हज़ार'), (100, 'सौ')):
        if n >= v:
            out.append(f'{U[n // v] if n // v < 100 else say(n // v)} {w}'); n %= v
    if n:
        out.append(U[n])
    return ' '.join(out)


def reads(s):
    c = {' '.join(U[int(x)] for x in s)}
    if len(s) <= 8:
        c.add(say(int(s)))
        if len(s) in (3, 4):
            c.add(say(int(s[:-2])) + ' ' + say(int(s[-2:])))
        if len(s) == 3:
            c.add(say(int(s[0])) + ' ' + say(int(s[1:])))   # 7:30 → 730 → सात तीस
    return sorted(c)


def variants(raw):
    t = re.sub(r'(?<=\d)[.,:](?=\d)', '', raw)
    parts = re.split(r'(\d+)', t)
    nums = [i for i, x in enumerate(parts) if x.isdigit()]
    if not nums or len(nums) > 4:
        return [raw]
    out = []
    for combo in itertools.product(*[reads(parts[i]) for i in nums]):
        q = list(parts)
        for i, r in zip(nums, combo):
            q[i] = ' ' + r + ' '
        out.append(''.join(q))
    return out[:256] + [raw]
