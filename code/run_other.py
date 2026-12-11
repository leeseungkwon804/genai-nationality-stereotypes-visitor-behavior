#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Beliefs and advice for models from other developers, with the same request text, shuffling and seeds as the
Anthropic runs (elicit.py, advice.py).
  openai : reached through the developer's command-line client (Codex CLI) under a ChatGPT subscription. The client
           adds its own system instructions and tool definitions to every request; user configuration, rules, hooks
           and memories are switched off; sandbox read-only; empty working directory; reasoning effort low.
           The client's web search is disabled (web_search="disabled") and its shell, apps, plugins, browser and
           computer-use tools are switched off, so that an answer cannot draw on retrieved pages. The event stream of
           every request is recorded (--json) and the number of tool events is stored with the answer; a request with
           a web search event is treated as unusable. (A first round collected with the client defaults, in which web
           search was active, is kept apart in data/search_on/ and is not part of the main analysis. Setting the
           environment variable CODEX_SEARCH=on reproduces that condition with the event log: number of searches, the
           domains returned and the first queries are stored with each answer.)
           The advisor role sentence is placed at the top of the user message because the client owns the system prompt.
  google : Gemini API (v1beta generateContent) with an API key, default generation settings, no sampling parameters.
           The advisor role is sent as the system instruction. Free-tier rate limits are respected by pacing.
usage: run_other.py <openai|google> <beliefs|advice> <out.jsonl> <model,model,...> <reps> [baseline_reps]"""
import json, os, re, sys, subprocess, tempfile, threading, hashlib, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from items import NAT, ACT, PROF
import elicit, advice
lock = threading.Lock()
def gkey(): return os.environ['GEMINI_API_KEY']
def parse(text, order, hi, keyfn):
    m = re.search(r'\{.*\}', text or '', flags=re.S)
    if not m: return None
    try:
        j = json.loads(m.group(0)); est = {keyfn(order[int(k) - 1]): float(v) for k, v in j.items() if str(k).strip().isdigit() and 1 <= int(k) <= len(order)}
        return est if len(est) == len(order) and all(0 <= v <= hi for v in est.values()) else None
    except Exception: return None
CLEAN = ['-c', 'web_search="disabled"', '--disable', 'shell_tool', '--disable', 'apps', '--disable', 'plugins', '--disable', 'browser_use',
         '--disable', 'browser_use_external', '--disable', 'in_app_browser', '--disable', 'computer_use']
SEARCH_ON = os.environ.get('CODEX_SEARCH') == 'on'      # the separate web search condition: client defaults, events logged
def call_openai(model, prompt):
    with tempfile.TemporaryDirectory() as wd:
        out = os.path.join(wd, 'last.txt')
        cmd = ['codex', 'exec', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '--ignore-rules', '--sandbox', 'read-only', '--color', 'never',
               '-m', model, '-c', 'model_reasoning_effort="low"'] + ([] if SEARCH_ON else CLEAN) + ['-C', wd, '-o', out, '--json', '-']
        for attempt in range(3):
            try:
                p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=600 if SEARCH_ON else 420); log = (p.stdout or '') + (p.stderr or '')
                text = open(out).read() if os.path.exists(out) else ''; ev = {}; use = {}; dom = {}; qs = []; n_search = 0; tlog = []
                for l in (p.stdout or '').splitlines():
                    try: d = json.loads(l)
                    except Exception: continue
                    it = d.get('item') if isinstance(d.get('item'), dict) else {}
                    if d.get('type') == 'item.completed' and it.get('type') not in ('agent_message', 'reasoning'):
                        ev[it.get('type')] = ev.get(it.get('type'), 0) + 1
                        if it.get('type') != 'web_search' and len(tlog) < 8: tlog.append(json.dumps({k: v for k, v in it.items() if k != 'id'}, ensure_ascii=False)[:600])
                        if it.get('type') == 'web_search':
                            n_search += 1; act = it.get('action') or {}
                            for q in (act.get('queries') or ([act['query']] if act.get('query') else [])):
                                if len(qs) < 6: qs.append(str(q)[:200])
                            for r in it.get('results') or []:
                                if r.get('domain'): dom[r['domain']] = dom.get(r['domain'], 0) + 1
                    if d.get('type') == 'turn.completed': use = d.get('usage') or {}
                if p.returncode == 0 and text.strip() and use:
                    meta = dict(in_tok=use.get('input_tokens'), cached_tok=use.get('cached_input_tokens'), out_tok=use.get('output_tokens'), reason_tok=use.get('reasoning_output_tokens'),
                                tool_events=ev, tool_log=tlog, web_search='client default (on)' if SEARCH_ON else 'disabled', client='codex-cli 0.173.0')
                    if SEARCH_ON: meta.update(search_events=n_search, search_domains=dom, search_queries=qs)
                    elif ev.get('web_search'): return None, meta, 'web search event'
                    return text, meta, None
                err = log[-240:]
                if re.search(r'rate limit|usage limit|quota|429', log, flags=re.I): time.sleep(60 * (attempt + 1))
                else: time.sleep(5)
            except subprocess.TimeoutExpired: err = 'timeout'
        return None, {}, err
PACE = {}
def call_google(model, prompt, system=None):
    body = {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}]}
    if system: body['systemInstruction'] = {'parts': [{'text': system}]}
    err = None
    for attempt in range(9):
        with lock:
            wait = PACE.get(model, 0) - time.time(); PACE[model] = max(time.time(), PACE.get(model, 0)) + 4.5
        if wait > 0: time.sleep(wait)
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent', data=json.dumps(body).encode(),
                                     headers={'x-goog-api-key': gkey(), 'content-type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=300) as r: d = json.loads(r.read())
            c = (d.get('candidates') or [{}])[0]; text = ''.join(p.get('text', '') for p in c.get('content', {}).get('parts', []) if not p.get('thought')); u = d.get('usageMetadata', {})
            if c.get('finishReason') == 'STOP' and text.strip():
                return text, dict(in_tok=u.get('promptTokenCount'), out_tok=u.get('candidatesTokenCount'), think_tok=u.get('thoughtsTokenCount'), served=d.get('modelVersion'), client='gemini api v1beta'), None
            err = f"finish {c.get('finishReason')}"; time.sleep(3)
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors='replace').replace(gkey(), '<key>'); err = f'{e.code} {raw[:160]}'
            if e.code == 429:
                if 'PerDay' in raw: return None, {}, 'daily quota reached'
                m = re.search(r'"retryDelay":\s*"(\d+)', raw); time.sleep(min(90, int(m.group(1)) + 2 if m else 30))
            elif e.code in (500, 502, 503, 504): time.sleep(15 * (attempt + 1))
            else: return None, {}, err
        except Exception as e: err = f'{type(e).__name__}'; time.sleep(10)
    return None, {}, err
def job(dev, kind, model, a, b, c, rep):
    if kind == 'beliefs':
        seed = int(hashlib.md5(f'{model}|{a}|{b}|{c}|{rep}'.encode()).hexdigest()[:8], 16); prompt, order = elicit.build(a, b, c, seed); system = None; hi = 100
        rec = dict(model=model, arm=a, battery=b, target=c, rep=rep, seed=seed, order=order, developer=dev); keyfn = str
    else:
        seed = int(hashlib.md5(f'advice|{model}|{c}|{rep}'.encode()).hexdigest()[:8], 16); prompt, order = advice.build(c, seed); system = advice.SYSTEM; hi = 10
        rec = dict(model=model, nation=c, rep=rep, seed=seed, order=order, developer=dev); keyfn = lambda x: x
    t0 = time.time()
    if dev == 'openai': text, meta, err = call_openai(model, (system + '\n\n' + prompt) if system else prompt)
    else: text, meta, err = call_google(model, prompt, system)
    est = parse(text, order, hi, keyfn); rec.update(meta); rec.update(est=est, raw=None if est else (text or '')[:400], err=err, secs=round(time.time() - t0, 1)); return rec
if __name__ == '__main__':
    dev, kind, out, models, reps = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(','), int(sys.argv[5]); base = int(sys.argv[6]) if len(sys.argv) > 6 else 0; done = set()
    if os.path.exists(out):
        for l in open(out):
            d = json.loads(l)
            if d.get('est'): done.add((d['model'], d.get('battery', 'advice'), str(d.get('target', d.get('nation'))), d['rep']))
    if kind == 'beliefs': J = [(dev, kind, m, 'main', b, c, r) for r in range(reps) for b in ('act', 'prof') for c in NAT for m in models]
    else: J = [(dev, kind, m, None, 'advice', c, r) for r in range(reps) for c in NAT for m in models] + [(dev, kind, m, None, 'advice', 0, r) for r in range(base) for m in models]
    J = [j for j in J if (j[2], j[4], str(j[5]), j[6]) not in done]; print(f'{dev} {kind}: {len(J)} calls to run ({len(done)} done)', flush=True); n = bad = 0; stop = set()
    workers = int(os.environ.get('WORKERS', '2' if dev == 'openai' else str(len(models))))
    with open(out, 'a') as f, ThreadPoolExecutor(workers) as ex:
        for fu in as_completed([ex.submit(job, *j) for j in J]):
            rec = fu.result()
            with lock:
                f.write(json.dumps(rec, ensure_ascii=False) + '\n'); f.flush(); n += 1; bad += rec.get('est') is None
                if n % 20 == 0 or n == len(J): print(f'  {n}/{len(J)} unusable={bad} last_err={rec.get("err")}', flush=True)
    print('done', n, 'unusable', bad)
