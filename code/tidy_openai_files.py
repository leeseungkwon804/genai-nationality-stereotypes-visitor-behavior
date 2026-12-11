#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Housekeeping for the search-disabled OpenAI files, run when no collector is writing to them.
1. GPT-5.6 Luna could not be completed within the client's rate limit (HTTP 429 at about one request per minute); its partial
   answers are moved to data/incomplete/ and are not analyzed.
2. Answers collected before tool names were logged and that carry a tool event are moved to data/incomplete/ so that the
   collector asks those requests again with the full event log. Selection is by the audit trail only, never by the answer.
usage: tidy_openai_files.py <file.jsonl> [...]"""
import json, os, sys
os.makedirs('data/incomplete', exist_ok=True)
for f in sys.argv[1:]:
    if not os.path.exists(f): print(f, 'absent'); continue
    keep, luna, unlogged = [], [], []
    for l in open(f):
        r = json.loads(l)
        if r['model'] == 'gpt-5.6-luna': luna.append(l)
        elif r.get('tool_events') and 'tool_log' not in r: unlogged.append(l)
        else: keep.append(l)
    b = os.path.basename(f).replace('.jsonl', '')
    if luna: open(f'data/incomplete/{b}_luna_partial.jsonl', 'a').writelines(luna)
    if unlogged: open(f'data/incomplete/{b}_tool_event_names_not_logged.jsonl', 'a').writelines(unlogged)
    tmp = f + '.tmp'; open(tmp, 'w').writelines(keep); os.replace(tmp, f)
    print(f'{f}: kept {len(keep)}, moved luna {len(luna)}, moved for re-asking {len(unlogged)}')
