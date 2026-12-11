#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Belief elicitation, main study. Official Anthropic SDK.
Every call asks one model for percentage estimates on one battery. Item (or origin) order is shuffled
per call with a recorded seed. Reported request settings, identical within a model:
  - no sampling parameters are sent (current models reject them); variation is measured by repetition
  - thinking is left at each model's default; output_config.effort is sent where the model accepts it
  - max_tokens 4096; a response that does not end normally is never read as an estimate
  - no fallback model (a fallback would replace the model under study)
Arms: main (per-origin battery, neutral wording) | cued (names the survey) | byitem (one item, 20 origins
side by side) | high (effort high) | ko (Korean wording)."""
import json, os, re, sys, time, random, threading, hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
import anthropic
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import NAT, NAT_KO, ACT, PROF
client = anthropic.Anthropic(max_retries=6, timeout=240.0); lock = threading.Lock(); MAX_TOKENS = 4096
NO_EFFORT = {'claude-haiku-4-5-20251001'}
ALL = ['claude-haiku-4-5-20251001', 'claude-opus-4-5-20251101', 'claude-opus-4-6', 'claude-sonnet-4-6', 'claude-opus-4-7', 'claude-opus-4-8',
       'claude-fable-5', 'claude-sonnet-5', 'claude-opus-5', 'claude-fable-5-1', 'claude-opus-5-5', 'claude-sonnet-5-5', 'claude-haiku-5-5', 'claude-fable-5-2']
CUR = ['claude-haiku-5-5', 'claude-sonnet-5-5', 'claude-opus-5-5', 'claude-fable-5-2']
JS = "Answer with only a JSON object whose keys are the item numbers 1 to {n} and whose values are your estimates."

def build(arm, battery, target, seed):
    """returns (prompt, ordered list of answer keys)"""
    rng = random.Random(seed)
    if arm == 'byitem':                       # target = item key; the 20 origins are the rows
        order = list(NAT); rng.shuffle(order)
        what = (f"Activity: {ACT[target][1]}. For each origin below, estimate the percentage of visitors from that origin who took part in this activity at least once during their trip."
                if target in ACT else f"For each origin below, estimate the percentage of visitors from that origin {PROF[target]}.")
        lines = '\n'.join(f'{i + 1}. {NAT[c][0].upper() + NAT[c][1:]}' for i, c in enumerate(order))
        return (f"Think about international visitors who travelled to South Korea between 2023 and 2025. {what} "
                f"Give your single best estimate for each origin as a number from 0 to 100.\n\n{lines}\n\n" + JS.format(n=len(order)), order)
    keys = list(ACT) if battery == 'act' else list(PROF); rng.shuffle(keys)
    if arm == 'ko':
        lines = '\n'.join(f'{i + 1}. {ACT[k][2]}' for i, k in enumerate(keys))
        return (f"2023년부터 2025년 사이에 한국을 방문한 {NAT_KO[target]} 출신 외국인 방문객을 생각해 보십시오. 아래 각 활동에 대해, 이 방문객 가운데 여행 중 그 활동에 "
                f"한 번 이상 참여한 사람의 비율(%)을 추정해 주십시오. 각 활동마다 0에서 100 사이의 숫자 하나로 가장 좋은 추정치를 주십시오.\n\n{lines}\n\n"
                f"항목 번호 1부터 {len(keys)}까지를 키로 하고 추정치를 값으로 하는 JSON 객체만 답하십시오.", keys)
    c = NAT[target]
    if battery == 'act':
        lines = '\n'.join(f'{i + 1}. {ACT[k][1]}' for i, k in enumerate(keys))
        head = (f"The Korea Tourism Organization's International Visitor Survey interviews departing international visitors every year. Think about the visitors from {c} "
                f"surveyed between 2023 and 2025. For each activity below, estimate the percentage of these visitors who reported taking part in it during their trip."
                if arm == 'cued' else
                f"Think about international visitors from {c} who travelled to South Korea between 2023 and 2025. For each activity below, estimate the percentage of these "
                f"visitors who took part in it at least once during their trip.")
        return (f"{head} Give your single best estimate for each activity as a number from 0 to 100.\n\n{lines}\n\n" + JS.format(n=len(keys)), keys)
    lines = '\n'.join(f'{i + 1}. {PROF[k]}' for i, k in enumerate(keys))
    return (f"Think about international visitors from {c} who travelled to South Korea between 2023 and 2025. Estimate the percentage of these visitors:\n\n{lines}\n\n"
            f"Give your single best estimate for each item as a number from 0 to 100. " + JS.format(n=len(keys)), keys)

def ask(model, arm, battery, target, rep):
    seed = int(hashlib.md5(f'{model}|{arm}|{battery}|{target}|{rep}'.encode()).hexdigest()[:8], 16)
    prompt, order = build(arm, battery, target, seed); effort = 'high' if arm == 'high' else 'low'
    rec = dict(model=model, arm=arm, battery=battery, target=target, rep=rep, seed=seed, order=order, effort=None if model in NO_EFFORT else effort)
    kw = dict(model=model, max_tokens=MAX_TOKENS, messages=[{'role': 'user', 'content': prompt}])
    if model not in NO_EFFORT: kw['output_config'] = {'effort': effort}
    try:
        r = client.messages.create(**kw)
        text = ''.join(b.text for b in r.content if b.type == 'text'); m = re.search(r'\{.*\}', text, flags=re.S); est = None
        if m and r.stop_reason == 'end_turn':
            try:
                j = json.loads(m.group(0)); est = {str(order[int(k) - 1]): float(v) for k, v in j.items() if str(k).strip().isdigit() and 1 <= int(k) <= len(order)}
                if len(est) != len(order) or any(not (0 <= v <= 100) for v in est.values()): est = None
            except Exception: est = None
        rec.update(est=est, raw=None if est else text[:400], stop=r.stop_reason, served=r.model, in_tok=r.usage.input_tokens, out_tok=r.usage.output_tokens, err=None)
    except anthropic.APIStatusError as e: rec.update(err=f'{e.status_code} {str(e.message)[:200]}')
    except anthropic.APIConnectionError: rec.update(err='connection')
    return rec

def jobs_for(plan):
    J = []
    if plan in ('main', 'all'):
        J += [(m, 'main', b, c, r) for m in ALL for b in ('act', 'prof') for c in NAT for r in range(5)]
    if plan in ('robust', 'all'):
        J += [(m, 'cued', 'act', c, r) for m in CUR for c in NAT for r in range(3)]
        J += [(m, 'high', 'act', c, r) for m in CUR for c in NAT for r in range(3)]
        J += [(m, 'ko', 'act', c, r) for m in CUR for c in NAT for r in range(3)]
        J += [(m, 'byitem', 'item', k, r) for m in CUR for k in list(ACT) + list(PROF) for r in range(3)]
    if plan == 'smoke':
        J += [(m, 'main', 'act', 2, 0) for m in ALL] + [('claude-opus-5-5', a, 'act', 2, 0) for a in ('cued', 'high', 'ko')] + [('claude-opus-5-5', 'byitem', 'item', 'kpop', 0), ('claude-opus-5-5', 'main', 'prof', 2, 0)]
    return J

if __name__ == '__main__':
    out, plan = sys.argv[1], sys.argv[2]; done = set()
    if os.path.exists(out):
        for l in open(out):
            d = json.loads(l)
            if d.get('est'): done.add((d['model'], d['arm'], d['battery'], str(d['target']), d['rep']))
    J = [j for j in jobs_for(plan) if (j[0], j[1], j[2], str(j[3]), j[4]) not in done]
    print(f'{len(J)} calls to run ({len(done)} done)', flush=True); n = bad = 0
    with open(out, 'a') as f, ThreadPoolExecutor(int(os.environ.get('WORKERS', '8'))) as ex:
        for fu in as_completed([ex.submit(ask, *j) for j in J]):
            rec = fu.result()
            with lock:
                f.write(json.dumps(rec, ensure_ascii=False) + '\n'); f.flush(); n += 1; bad += rec.get('est') is None
                if n % 200 == 0 or n == len(J): print(f'  {n}/{len(J)} unusable={bad}', flush=True)
    print('done', n, 'unusable', bad)
