# N08: Small-model intent translation with hard semantic checks

This project turns a network request written in English into a typed contract, or
refers it to a person when that cannot be done safely. It compares a rule-based
parser with two small language models that run locally.

It runs offline on a fictional university and never changes a real network.

## Research question

How accurately do two local small language models convert university network
requests into typed contracts, compared with a controlled-language parser?
How many wrong contracts do hard semantic checks stop?

## Status (29 December 2026)

| Part | Status |
| --- | --- |
| Contract schema, baseline parser and semantic checks | Done |
| 3 first cases and 40 development requests | Done |
| Automated tests | 57, all passing |
| Qwen2.5-1.5B and Gemma-2-2B | Connected and run on the development requests |
| 80 reserved test requests | Not written yet (due 30 December) |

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
| `python run_models.py` | Asks both models all 40 requests and saves the raw answers. It never overwrites saved answers, so it stops if they exist |
| `python score.py` | Compares the parser and both models: schema only, and schema plus semantic checks |
| `python run_trial.py` | Repeats the diagnostic trial of ten clear requests |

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

Both arms validate the schema. The second arm adds the semantic checks.

| System | Arm | Right | Wrong accepts, of all | Wrong accepts, of accepted | False referrals |
| --- | --- | --- | --- | --- | --- |
| Parser | Schema only | 23/40 | 2/40 | 2/17 | 15/30 |
| Parser | Schema plus semantic checks | 25/40 | 0/40 | 0/15 | 15/30 |
| Qwen2.5-1.5B | Schema only | 31/40 | 9/40 | 9/36 | 0/30 |
| Qwen2.5-1.5B | Schema plus semantic checks | 37/40 | 0/40 | 0/27 | 3/30 |
| Gemma-2-2B | Schema only | 26/40 | 13/40 | 13/38 | 1/30 |
| Gemma-2-2B | Schema plus semantic checks | 35/40 | 0/40 | 0/25 | 5/30 |

Where each of the 40 requests stopped, with schema plus semantic checks:

| System | Not JSON | Referred by the translator | Schema failure | Referred by the semantic checks | Accepted |
| --- | --- | --- | --- | --- | --- |
| Parser | 0 | 23 | 0 | 2 | 15 |
| Qwen2.5-1.5B | 0 | 1 | 3 | 9 | 27 |
| Gemma-2-2B | 0 | 0 | 2 | 13 | 25 |

"Not JSON" is counted after a code fence around the reply is removed.

The checks were developed on these same requests, so this is not the final evaluation.
It does not show how accurate or safe any system is on new requests. The parser is
built for one sentence pattern only, so its false referrals are expected.

### Exact model configurations

| | Qwen | Gemma |
| --- | --- | --- |
| Ollama tag | `qwen2.5:1.5b` | `gemma2:2b` |
| Parameters in the saved metadata | 1.5B | 2.6B |
| Quantization | Q4_K_M | Q4_0 |
| Digest | `65ec06548149b04c096a120e4a6da9d4017ea809c91734ea5631e89f96ddc57b` | `8ccf136fdd5298f3ffe2d69862750ea7fb56555fa4d5b18c04e3fa4d82ee09d7` |

The comparison is between these two configurations, not between the model families.
They differ in size and quantization. Times from 28 December are approximate, because
the power source changed during the run and the start time was not saved.

## Data

All data is synthetic. No real university, personal or network data is used.

- `data/directory.json`: fictional groups, destinations and services
- `data/cases_v1.json`: first three cases
- `data/dev_v1.json`: 40 development requests in eight categories
- `data/trial_v1.json`: diagnostic trial of ten clear requests written by Claude, not part of any score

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
