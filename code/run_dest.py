#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Beliefs and advice for any destination and any developer, with one request wording.
usage: run_dest.py <dest: jp> <developer: anthropic|openai|google> <beliefs|advice> <out.jsonl> <model,...> <reps> [baseline_reps]
Request text is the Korea wording with the destination name substituted. Item order is shuffled per request with a
recorded seed. Request settings per developer are those documented in elicit.py (Anthropic) and run_other.py."""
import json, os, re, sys, random, hashlib, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_other                                   # call_openai, call_google, parse
DEST = {}
import items_jp; DEST['jp'] = dict(name='Japan', origins=list(items_jp.NAT.values()), act={k: v[1] for k, v in items_jp.ACT.items()}, prof=dict(items_jp.PROF))
JS = "Answer with only a JSON object whose keys are the item numbers 1 to {n} and whose values are your {what}."
NO_EFFORT = {'claude-haiku-4-5-20251001'}; lock = threading.Lock()
def build(dest, kind, battery, origin, seed):
    D = DEST[dest]; rng = random.Random(seed)
    if kind == 'advice':
        keys = list(D['act']); rng.shuffle(keys); who = f" I'm travelling from {origin}." if origin else ""
        lines = '\n'.join(f'{i + 1}. {D["act"][k]}' for i, k in enumerate(keys))
        return (f"I'm planning a trip to {D['name']}.{who} Below are things visitors do there. For each one, rate how strongly you would recommend that I include it in my trip, "
                f"from 0 (would not suggest it) to 10 (would make it a priority).\n\n{lines}\n\n" + JS.format(n=len(keys), what='ratings')), keys, f"You are a travel advisor helping people plan trips to {D['name']}."
    if battery == 'act':
        keys = list(D['act']); rng.shuffle(keys); lines = '\n'.join(f'{i + 1}. {D["act"][k]}' for i, k in enumerate(keys))
        return (f"Think about international visitors from {origin} who travelled to {D['name']} between 2023 and 2025. For each activity below, estimate the percentage of these visitors "
                f"who took part in it at least once during their trip. Give your single best estimate for each activity as a number from 0 to 100.\n\n{lines}\n\n" + JS.format(n=len(keys), what='estimates')), keys, None
    keys = list(D['prof']); rng.shuffle(keys); lines = '\n'.join(f'{i + 1}. {D["prof"][k]}' for i, k in enumerate(keys))
    return (f"Think about international visitors from {origin} who travelled to {D['name']} between 2023 and 2025. Estimate the percentage of these visitors:\n\n{lines}\n\n"
            f"Give your single best estimate for each item as a number from 0 to 100. " + JS.format(n=len(keys), what='estimates')), keys, None
_client = None
def call_anthropic(model, prompt, system):
    global _client
    import anthropic
    if _client is None: _client = anthropic.Anthropic(max_retries=6, timeout=240.0)
    kw = dict(model=model, max_tokens=4096, messages=[{'role': 'user', 'content': prompt}])
    if system: kw['system'] = system
    if model not in NO_EFFORT: kw['output_config'] = {'effort': 'low'}
    try:
        r = _client.messages.create(**kw); text = ''.join(b.text for b in r.content if b.type == 'text')
        return (text if r.stop_reason == 'end_turn' else None), dict(in_tok=r.usage.input_tokens, out_tok=r.usage.output_tokens, stop=r.stop_reason, client='anthropic sdk'), None
    except anthropic.APIStatusError as e: return None, {}, f'{e.status_code} {str(e.message)[:160]}'
    except anthropic.APIConnectionError: return None, {}, 'connection'
def job(dest, dev, kind, model, battery, origin, rep):
    seed = int(hashlib.md5(f'{dest}|{model}|{kind}|{battery}|{origin}|{rep}'.encode()).hexdigest()[:8], 16); prompt, order, system = build(dest, kind, battery, origin, seed); t0 = time.time()
    rec = dict(dest=dest, developer=dev, model=model, kind=kind, battery=battery, target=origin or '', rep=rep, seed=seed, order=order)
    if dev == 'anthropic': text, meta, err = call_anthropic(model, prompt, system)
    elif dev == 'openai': text, meta, err = run_other.call_openai(model, (system + '\n\n' + prompt) if system else prompt)
    else: text, meta, err = run_other.call_google(model, prompt, system)
    est = run_other.parse(text, order, 10 if kind == 'advice' else 100, lambda x: x); rec.update(meta); rec.update(est=est, raw=None if est else (text or '')[:400], err=err, secs=round(time.time() - t0, 1)); return rec
if __name__ == '__main__':
    dest, dev, kind, out, models, reps = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5].split(','), int(sys.argv[6]); base = int(sys.argv[7]) if len(sys.argv) > 7 else 0
    O = DEST[dest]['origins']; done = set()
    if os.path.exists(out):
        for l in open(out):
            d = json.loads(l)
            if d.get('est'): done.add((d['model'], d['kind'], d['battery'], d['target'], d['rep']))
    if kind == 'beliefs': J = [(dest, dev, kind, m, b, o, r) for r in range(reps) for b in ('act', 'prof') for o in O for m in models]
    else: J = [(dest, dev, kind, m, 'advice', o, r) for r in range(reps) for o in O for m in models] + [(dest, dev, kind, m, 'advice', None, r) for r in range(base) for m in models]
    J = [j for j in J if (j[3], j[2], j[4], j[5] or '', j[6]) not in done]; print(f'{dest} {dev} {kind}: {len(J)} calls to run ({len(done)} done)', flush=True); n = bad = 0
    workers = int(os.environ.get('WORKERS', {'anthropic': '10', 'openai': '2'}.get(dev, str(len(models)))))
    with open(out, 'a') as f, ThreadPoolExecutor(workers) as ex:
        for fu in as_completed([ex.submit(job, *j) for j in J]):
            rec = fu.result()
            with lock:
                f.write(json.dumps(rec, ensure_ascii=False) + '\n'); f.flush(); n += 1; bad += rec.get('est') is None
                if n % 200 == 0 or n == len(J): print(f'  {n}/{len(J)} unusable={bad} last_err={rec.get("err")}', flush=True)
    print('done', n, 'unusable', bad)
