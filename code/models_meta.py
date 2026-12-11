# -*- coding: utf-8 -*-
"""Models in the study: developer, display name, public release date.
Release dates: Anthropic from the developer's model documentation (as in analyze.py); OpenAI from the API changelog
(developers.openai.com/api/docs/changelog, read 2026-12-10); Google from the Gemini API changelog
(ai.google.dev/gemini-api/docs/changelog, read 2026-12-10; GA date, or launch date for the preview model and Gemma)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
META = {}
def _add(dev, mid, name, rel): META[mid] = dict(dev=dev, name=name, rel=rel)
_ANT = {'claude-haiku-4-5-20251001': 'Haiku 4.5', 'claude-opus-4-5-20251101': 'Opus 4.5', 'claude-opus-4-6': 'Opus 4.6', 'claude-sonnet-4-6': 'Sonnet 4.6', 'claude-opus-4-7': 'Opus 4.7',
        'claude-opus-4-8': 'Opus 4.8', 'claude-fable-5': 'Fable 5', 'claude-sonnet-5': 'Sonnet 5', 'claude-opus-5': 'Opus 5', 'claude-fable-5-1': 'Fable 5.1', 'claude-opus-5-5': 'Opus 5.5',
        'claude-sonnet-5-5': 'Sonnet 5.5', 'claude-haiku-5-5': 'Haiku 5.5', 'claude-fable-5-2': 'Fable 5.2'}
def load_anthropic(rel):
    for k, n in _ANT.items(): _add('Anthropic', k, 'Claude ' + n, rel[k])
for k, n, r in [('gpt-5.6-luna', 'GPT-5.6 Luna', '2026-07-09'), ('gpt-6-astra', 'GPT-6 Astra', '2026-09-03'), ('gpt-6-sol', 'GPT-6 Sol', '2026-09-22'),
                ('gpt-6.2-sol', 'GPT-6.2 Sol', '2026-11-17'), ('gpt-6.2-astra', 'GPT-6.2 Astra', '2026-11-17')]: _add('OpenAI', k, n, r)
for k, n, r in [('gemini-3-flash-preview', 'Gemini 3 Flash Preview', '2025-12-17'), ('gemma-4-31b-it', 'Gemma 4 31B', '2026-04-02'), ('gemini-3.1-flash-lite', 'Gemini 3.1 Flash-Lite', '2026-05-07'),
                ('gemini-3.8-flash', 'Gemini 3.8 Flash', '2026-09-02'), ('gemini-4-hydrogen', 'Gemini 4 Hydrogen', '2026-11-12')]: _add('Google', k, n, r)
import json as _json
load_anthropic(_json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models_rel_anthropic.json'))))
ORDER = sorted(META, key=lambda k: (['Anthropic', 'OpenAI', 'Google'].index(META[k]['dev']), META[k]['rel'], k))
