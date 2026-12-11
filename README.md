# Nationality Stereotypes in Generative AI and the Actual Behavior of International Visitors

Code, requests, model answers, aggregated survey shares, the dated analysis plan, supplementary tables, and the files behind every table and figure of the manuscript of this title.

The same files are submitted with the manuscript as Supplementary File S1.

## Contents

| Path | What it is |
|---|---|
| `prompts.md` | Exact wording of every request for both destinations, with the item and origin lists (English wording as sent; Korean and Japanese wording as in the questionnaires) |
| `analysis_plan/` | The note that fixed the comparison across destinations (shared origins and items, the portable and destination-specific parts, two expectations) before any answer about Japan was analyzed |
| `code/items.py`, `code/items_jp.py` | Origins and items for Korea and for Japan |
| `code/truth2.py` | Builds the Korean record from the survey microdata (items matched by wording in every wave) |
| `code/truth_jp.py` | Builds the Japanese record from the Japan Tourism Agency's calendar-year tables (rows and columns located by their printed labels) |
| `code/elicit.py`, `code/advice.py` | Belief elicitation and advice experiment, Korea, Anthropic models (main arm and the four robustness arms) |
| `code/run_other.py` | The same requests for Korea, OpenAI and Google models; also holds the request functions for those two routes |
| `code/run_dest.py` | Beliefs and advice for Japan, all three developers |
| `code/models_meta.py`, `code/models_rel_anthropic.json` | Model names, developers and release dates |
| `code/analyze_multi.py`, `code/analyze_multi_lib.py` | Accuracy components, benchmarks and bootstrap intervals for both destinations (Table 2, Figure 1, Supplementary Table S1) |
| `code/analyze_cross.py` | Portable and destination-specific parts (Table 3, Figure 4) |
| `code/analyze_cross_explore.py` | Exploratory check reported at the end of Section 4.4 (Supplementary Table S4) |
| `code/analyze_items_multi.py` | Item-level results for the pooled recent models (Figure 2, Supplementary Table S2) |
| `code/analyze_advice_multi.py` | Advice experiment (Table 5, Figure 5, Supplementary Table S3) |
| `code/analyze_searchon.py` | The web search condition (Table 6, Supplementary Tables S6 and S7) |
| `code/analyze.py`, `code/analyze_advice.py`, `code/tables.py` | Korean robustness arms (Table 4, Supplementary Table S5) |
| `code/tables_v2.py`, `code/figs_v2.py` | Tables 1 to 6, Supplementary Tables S1 to S7, Figures 1 to 5 |
| `code/quoted_numbers.py` | Computes every number quoted in the text from the result files (`results/numbers.json`) |
| `code/tidy_openai_files.py` | Housekeeping described under "Answers that are not analyzed" |
| `data/truth_cells.csv`, `data/jp_truth_cells.csv` | Weighted share, number of respondents and standard error for every origin and item: all three years pooled and each year (Korea also for the leisure, first-visit and independent-traveler subsets) |
| `data/beliefs.jsonl`, `data/advice.jsonl` | Korea, Anthropic models (beliefs include the robustness arms) |
| `data/beliefs_openai.jsonl`, `data/advice_openai.jsonl`, `data/beliefs_google.jsonl`, `data/advice_google.jsonl` | Korea, OpenAI and Google models |
| `data/jp_beliefs_*.jsonl`, `data/jp_advice_*.jsonl` | Japan, by developer |
| `data/search_on/` | The web search condition: belief answers of the four OpenAI models collected with the client's web search active (and the advice answers of that first round, which are not analyzed) |
| `data/incomplete/`, `data/pilot/` | Answers that are not analyzed (see below) |
| `results/` | Result files and analysis logs |
| `manuscript_tables/` | Tables 1 to 6 and Supplementary Tables S1 to S7 as CSV |
| `figures/` | Figures 1 to 5, 600 dpi |

Each line of a `.jsonl` file is one request with the model, destination, origin, repetition, shuffle seed, item order and the parsed answer (`est`). Records from the OpenAI route also carry token counts and the tool events of the request (`tool_events`, `tool_log`); records collected for the search condition after the client default was noticed carry the number of searches, the sites returned and the first queries (`search_events`, `search_domains`, `search_queries`).

## Supplementary tables

| File | Content |
|---|---|
| `manuscript_tables/tableS1_components.csv` | All accuracy components for every model and destination |
| `manuscript_tables/tableS2_items.csv` | Item-level results for the pooled models released since September 2026 |
| `manuscript_tables/tableS3_advice.csv` | Advice experiment: shift, run-to-run variation, split-half correlation, correlations and coefficients |
| `manuscript_tables/tableS4_cross_exploratory.csv` | Exploratory regression of believed deviations on the survey deviations of both destinations |
| `manuscript_tables/tableS5_robustness_full.csv` | Every accuracy component for every robustness condition (Korea) |
| `manuscript_tables/tableS6_search.csv` | Web search condition: components with and without search, and search behavior in the logged requests |
| `manuscript_tables/tableS7_search_sites.csv` | Sites returned to the logged requests of the web search condition |

## Survey records

**Korea.** The International Visitor Survey microdata (2023, 2024 and 2025 waves) are distributed by the Korea Tourism Data Lab at https://know.tour.go.kr on registration and are not redistributed here. `code/truth2.py` expects the three downloaded archives as `data_raw/2023.zip`, `data_raw/2024.zip` and `data_raw/2025.zip`.

**Japan.** The calendar-year tables of the International Visitor Survey are published by the Japan Tourism Agency at https://www.mlit.go.jp/kankocho/tokei_hakusyo/gaikokujinshohidoko.html. `code/truth_jp.py` expects the final tables for 2023, 2024 and 2025 (files `002020300.xls`, `002022649.xls` and `002025515.xls` as downloaded on 10 December 2026), converted to `.xlsx` and placed in `data_raw_jp/converted/`.

Everything downstream of `data/truth_cells.csv` and `data/jp_truth_cells.csv` runs without the source files.

## Reproducing the analysis

```bash
mkdir -p out tables tables_v2 figs_v2
python3 code/analyze.py                 # Korean robustness arms
python3 code/analyze_advice.py
python3 code/tables.py                  # robustness tables, written to tables/
python3 code/analyze_multi.py           # NBOOT=2000 by default
python3 code/analyze_cross.py
python3 code/analyze_cross_explore.py
python3 code/analyze_advice_multi.py
python3 code/analyze_items_multi.py
python3 code/analyze_searchon.py
python3 code/tables_v2.py               # writes tables_v2/
python3 code/figs_v2.py                 # writes figs_v2/
python3 code/quoted_numbers.py          # writes out/numbers.json
```

The scripts read `data/` and write to `out/`, `tables/`, `tables_v2/` and `figs_v2/` relative to the working directory, and never to the folders that hold the outputs used in the manuscript: `results/`, `manuscript_tables/` and `figures/`. A run reproduces those outputs in `out/` (result files), `tables_v2/` (tables) and `figs_v2/` (figures); `tables/` receives intermediate tables. Analysis used Python 3.12.2 with NumPy 1.26.4, pandas 2.2.2, SciPy 1.13.1 and Matplotlib 3.10.8. Bootstrap seeds are fixed in the scripts.

## Repeating the data collection

Request settings, identical within a model:

- no sampling parameter for any model;
- **Anthropic** (Python software development kit, anthropic 2.19.0; API key in the environment): default reasoning configuration with the reasoning effort setting at `low` wherever accepted (`high` in the high-effort arm; Haiku 4.5 does not accept the setting); output limit 4096 tokens; an answer is read only if the response ended normally; no tools;
- **Google** (Gemini API, `v1beta` `generateContent`; key in the environment variable `GEMINI_API_KEY`): default generation settings; the advisor role is the system instruction; no tools; requests are paced to the free tier's limits;
- **OpenAI** (Codex CLI 0.173.0 under a ChatGPT subscription): `codex exec --skip-git-repo-check --ephemeral --ignore-user-config --ignore-rules --sandbox read-only -m <model> -c 'model_reasoning_effort="low"' -c 'web_search="disabled"' --disable shell_tool --disable apps --disable plugins --disable browser_use --disable browser_use_external --disable in_app_browser --disable computer_use --json`, run in an empty directory. The client adds its own system instructions, so the advisor role sentence is placed at the top of the user message. The event stream of every request is stored with the answer. None of the 1480 analyzed requests contains a search; in 30 the model called the client's two resource-listing utilities (`list_mcp_resources`, `list_mcp_resource_templates`), which returned empty lists;
- no fallback model for any request.

Data were collected on 10 December 2026. Model answers are not deterministic, so a repeat will not return identical numbers; the repetitions in `data/` measure that variation.

## The web search condition

Codex CLI enables web search by default. The first round of requests to the OpenAI models was collected with that default, and the event log showed the models searching for the survey tables. That round was set aside and every OpenAI request was collected again with search disabled; the main analysis uses the second collection only. The first-round belief answers are in `data/search_on/` and are analyzed only as the separate condition of Sections 3.7 and 4.8.

- `check_request_prompt.txt`, `check_request_events.jsonl`: the check request that showed the searches (one belief request to GPT-6.2 Sol with the event stream on), and the full event stream it produced.
- `check_tools_listed_client_default.txt`, `check_tools_listed_search_disabled.txt`: the tools the model reported having under the client defaults and under the settings used for the main analysis.
- First-round records carry a token count and a count of shell commands only. The requests added later to complete the condition were collected with the same client defaults and the event stream recorded (set `CODEX_SEARCH=on` for `code/run_other.py` and `code/run_dest.py`): 188 about Japan, which complete its three repetitions, and 20 about Korea from a fourth repetition that was stopped early and is not used in the estimates. These records carry the number of searches, the sites returned and the first queries.
- Under the client defaults the model also has a shell in a read-only sandbox without network access. In 42 logged requests it used the shell, in all but one to try to download the publisher's files or to check for the software needed to read them. In the remaining request it read the description of a tool installed on the host computer and printed that tool's usage text; collection under the client defaults was stopped at that point. The two log entries of that request are replaced by a note in the file, because they contain paths on the host computer. Nothing else in the data has been edited.

## Answers that are not analyzed

- `data/incomplete/*luna*`: GPT-5.6 Luna could not be completed with search disabled because the client limited it to about one request a minute (HTTP 429). Its partial answers, and its first-round answers with search active, are kept here.
- `data/incomplete/*tool_event_names_not_logged*`: 14 search-disabled answers that were collected before tool names were logged and that carried a tool event. These requests were asked again with the full event log. The selection used the audit trail only and never the answer.
- `data/incomplete/*google_stopped_at_daily_limit*`: three further Google models (Gemini 3 Flash Preview, Gemini 3.8 Flash, Gemini 4 Hydrogen) were stopped by the free tier's daily request limit before one repetition was complete.
- `data/incomplete/jp_advice_google_third_repetition_partial.jsonl`: the Google service became unavailable (HTTP 503) during the third repetition of the advice requests about Japan. The analysis of the Google models' advice on Japan uses the two complete repetitions; the partial third is kept here.
- `data/search_on/kr_advice_openai_searchon.jsonl`: advice answers of the first OpenAI round.
- `data/pilot/`: the 240-answer pilot on four Anthropic models and an early probe of the OpenAI route.

## Models

claude-haiku-4-5-20251001, claude-opus-4-5-20251101, claude-opus-4-6, claude-sonnet-4-6, claude-opus-4-7, claude-opus-4-8, claude-fable-5, claude-sonnet-5, claude-opus-5, claude-fable-5-1, claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5, claude-fable-5-2 (Anthropic); gpt-6-astra, gpt-6-sol, gpt-6.2-astra, gpt-6.2-sol (OpenAI); gemma-4-31b-it, gemini-3.1-flash-lite (Google).

Release dates are in Table 1 and `code/models_meta.py`.

## License

MIT License; see `LICENSE`. The survey microdata are not part of this repository and remain subject to the terms of their publishers.
