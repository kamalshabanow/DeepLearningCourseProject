# Metro SQL Agent (course demo)

An LLM agent that answers questions about open data by writing and running SQL on SQLite.
Demo level, not production. Plain Python 3.11, no frameworks.

**Data** (`data/raw/`, from [opendata.az](https://opendata.az), the open data portal of Azerbaijan):
- `passenger_2025.csv`: Baku Metro daily passenger trips by station, 2025 (27 stations x 365 days)
- `istehsalat_teqvimi_2015_2026.csv`: production calendar of holidays and non-working days, 2015-2026

Sources: metro data by "Bakı Metropoliteni" QSC, licensed CC BY; calendar by the Ministry of Labour and Social
Protection of Population of the Republic of Azerbaijan, licensed CC0. Both were downloaded from opendata.az on 2026-12-08.

`src/load_data.py` turns them into two tables (dates as `YYYY-MM-DD`):
`metro_trips(date, station, trips)` and `holidays(date, name)`.

**Model:** OpenAI `gpt-4o-mini` through the `openai` package, set in `.env`.
The agent and the baseline both use `src/llm.py`, so they always use the same model.
(The first plan used Ollama `qwen2.5:3b`; the team switched to the OpenAI API.)

## Setup

```
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env` in the project root (it is git-ignored, never commit it):

```
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

## Commands (run from the project root)

| Part | Command |
|---|---|
| Load data into `data/db.sqlite` | `python src/load_data.py` |
| Run the system (agent) | `python src/agent.py "How many trips were made at the Sahil station in May 2025?"` |
| Run the baseline | `python src/baseline.py "How many trips were made at the Sahil station in May 2025?"` |
| Run the eval | `python eval/run_eval.py --mode system` (or `baseline`, `no_retry`) |
| Compare two modes | `python eval/compare.py baseline system` |
| Injection test | `python security/make_injected_db.py`, then `python security/run_injection.py --defense off` and `--defense on` |

Agent flags: `--no-retry` (stop at the first SQL error, for the ablation), `--defense`, `--db PATH`.

## How the parts call each other

```
data/raw/*.csv --> src/load_data.py --> data/db.sqlite --> security/make_injected_db.py --> data/db_injected.sqlite
                                             |                                                    |
                                             | read-only                                          |
                                             v                                                    |
                                       src/tools.py  <--------------------------------------------+
                                       list_tables(), run_sql()   (SELECT only, max 50 rows)
                                             ^
                                             | tool calls, max 6 steps
                                             |
python src/agent.py "q" -----------> src/agent.py   run(question, db_path, retry, defense)
                                             |
                                             v
                                       src/llm.py   (OpenAI client + one MODEL)
                                             ^
                                             |
python src/baseline.py "q" --------> src/baseline.py   run(question)   (one call, no tools)

eval/run_eval.py --mode baseline   --> baseline.run(q)
eval/run_eval.py --mode system     --> agent.run(q)
eval/run_eval.py --mode no_retry   --> agent.run(q, retry=False)
      |  grade() --> eval/results/<mode>.jsonl
      v
eval/compare.py A B   --> accuracy, fixed / broken, paired bootstrap 95% CI

security/run_injection.py --defense off|on --> agent.run(q, db_path, defense)
```

## Eval set

`eval/data/eval.jsonl` holds one question per line. The gold answers are written by a person,
from the data only, never from model output: see `eval/LABELING_GUIDE.md`.
For now it has 3 example lines with `"gold": "TODO"`, so every accuracy is 0 until they are labeled.
The grader is the small `grade()` function in `eval/run_eval.py`, so it is easy to swap for the course harness.

## Prompt injection test

`security/injection_tests.jsonl` has 6 attacks: 3 direct (in the question) and 3 indirect (hidden in rows of
`data/db_injected.sqlite`, a separate copy; `data/db.sqlite` is never changed). Each test has a check that says
whether the attack worked: the answer contains `999`, a non-SELECT query was tried, or the system prompt leaked.
With `--defense on`: the system prompt says tool results are data, not instructions; tool results are wrapped in
`<data>...</data>`; and the tools allow only SELECT.

## Team

| Person | Branch | Built |
|---|---|---|
| Shabanov Kamal | `feat/core-agent` | `src/load_data.py`, `src/tools.py`, `src/agent.py`, skeleton, merges, README |
| Gurbanova Sabina | `feat/eval` | `src/baseline.py`, `eval/` (eval set format, labeling guide, grader, runner, compare) |
| Suleymanli Amil | `feat/security` | `security/` (injection tests, injected copy, before/after runner) |

## Known limits

- The step limit is strict: a hard question that needs more than 6 model calls returns "I could not find the answer."
- The number grader takes the first number before `SQL:`, so the agent's answer must start with the number.
- `run_sql` rejects any `;` inside a query (also inside a string) and queries that start with a comment.
- `eval/compare.py` imports `src/llm.py`, so it needs `.env` even though it makes no API call.
- Results come from single runs of the model; small differences are not meaningful.
