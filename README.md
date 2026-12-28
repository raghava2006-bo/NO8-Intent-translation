# N08: Small-model intent translation with hard semantic checks

This project turns a network request written in English into a typed contract, or
refers it to a person when that cannot be done safely. It compares a rule-based
parser with two small language models that run locally.

It runs offline on a fictional university and never changes a real network.

## Research question

How accurately do two local small language models convert university network
requests into typed contracts, compared with a controlled-language parser?
How many wrong contracts do hard semantic checks stop?

## Status (28 December 2026)

| Part | Status |
| --- | --- |
| Contract schema, baseline parser and semantic checks | Done |
| 3 first cases and 40 development requests | Done |
| Automated tests | 46, all passing |
| Qwen2.5-1.5B and Gemma-2-2B | Connected and run on the development requests |
| 80 reserved test requests | Not written yet (planned 29 December) |

## Setup

You need Python 3.9 or newer and Git. No other packages are needed. It was
developed on Windows 11 with Python 3.15.

```
git clone https://github.com/raghava2006-bo/NO8-Intent-translation.git
cd NO8-Intent-translation
python run.py
```

The last line should be `3/3 cases match the expected output`.

## Commands

| Command | What it does |
| --- | --- |
| `python run.py` | Runs the normal, failure and boundary cases |
| `python run.py --cases dev_v1.json` | Runs the 40 development requests |
| `python run.py "Deny guests to reach the exam server, Friday 08:00-18:00"` | Runs one request |
| `python -m unittest -v` | Runs the automated tests |
| `python check_data.py` | Checks the development requests for mistakes |
| `python add_request.py` | Adds or replaces a development request |
| `python run_models.py` | Asks both models all 40 requests and saves the raw answers |
| `python score.py` | Compares the parser and both models, without and with the checks |

The models need [Ollama](https://ollama.com) with `ollama pull qwen2.5:1.5b` and
`ollama pull gemma2:2b`. `score.py` and the tests work without Ollama.

The first two save expected and actual results in `outputs/`. The development run
prints `FAIL` for requests the baseline cannot handle. These are results, not
crashes.

## Baseline results on the development requests

These results are preliminary. The final evaluation uses separate requests.

| Measure | Result |
| --- | --- |
| All requests matching the expected answer | 25/40 |
| Controlled wording | 20/20 |
| Free wording | 5/20 |
| Correct contracts, of the 30 that should be accepted | 15/30 |
| Correct referrals, of the 10 that should be referred | 10/10 |
| Wrong contracts accepted | 0/40 |

The controlled requests were written to fit the parser's grammar, so 20/20 is
expected. No wrong acceptance was observed on these 40 development requests.
The baseline refuses free wording that a person would understand.

## First model comparison on the development requests

| System | Right without checks | Right with checks | Wrong accepted without checks | Wrong accepted with checks |
| --- | --- | --- | --- | --- |
| Parser | 23/40 | 25/40 | 2/40 | 0/40 |
| Qwen2.5-1.5B | 31/40 | 37/40 | 9/40 | 0/40 |
| Gemma-2-2B | 26/40 | 35/40 | 13/40 | 0/40 |

The checks were developed on these same requests, so this is not the final evaluation.

## Data

All data is synthetic. No real university, personal or network data is used.

- `data/directory.json`: fictional groups, destinations and services
- `data/cases_v1.json`: first three cases
- `data/dev_v1.json`: 40 development requests in eight categories

Of the 40 development requests, 7 were written by the student and 33 were
generated with Claude. The `written_by` field records this for each request.

## Project files

| Path | Contents |
| --- | --- |
| `src/` | Schema, parser, checks and workflow |
| `tests/` | Automated tests |
| `outputs/` | Saved expected and actual results |
| `docs/architecture.md` | Workflow, contract fields and design decisions |
| `docs/known-failures.md` | What does not work yet, with examples |
| `docs/work-plan.pdf` | Individual work plan |
| `diary.md` | Daily project diary, including use of AI assistance |
