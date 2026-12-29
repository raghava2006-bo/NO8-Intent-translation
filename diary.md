# Project Diary

## 25 December 2026

**Done**
- Selected project N08 and prepared the work plan.
- Created the GitHub repository and OneDrive folder.
- Wrote the README.

**Problems**
- None so far.

**Next (26 December)**
- Contract schema, baseline parser and first three test cases.
- ## 26 December 2026

**Done**
- Added the contract schema, fictional directory and baseline parser.
- Saved normal, failure and boundary cases with expected outputs.

**Commands and actual results**
- `python run.py`: 3/3 cases match the expected output.
- `python -m unittest -v`: 8 tests ran, all passed.

**Problems**
- First git clone failed because the link was a placeholder. Uploaded through the GitHub website instead.

**Known limits**
- The parser refers free wording such as "Do not let guests reach...".
- Denial-word and scope checks are not written yet.
## 27 December 2026

**Bug found and fixed**
- Problem: "gpu lab , thursday" was refused because of the space before the comma.
- Cause: the parser kept the extra space, so the name did not match the directory.
- Fix: added `text.strip()` to `official_name()` in `src/baseline.py`.
- Result: the request is now accepted, and all 8 tests pass.



**Next (27 December)**
- 40 development requests, remaining checks, README and architecture notes.
- Failures : "the baseline can't read a list of days".

### 27 December 2026, continued

**Done**
- Completed 40 development requests with expected answers.
- Added checks for denial words, names and left-out groups.
- Added the README, architecture and known-failures documents.

**Commands and actual results**
- `python run.py`: 3/3 cases match.
- `python run.py --cases dev_v1.json`: 25/40 match (controlled 20/20, free 5/20).
- `python -m unittest -v`: 16 tests ran, all passed.

**Problem**
- Commit 58bf450 labelled 32 of Claude's requests as written by me. The next commit
  (677b490) corrected the labels.

**AI assistance**
- Claude wrote 33 of the 40 requests and their expected answers, the new checks and tests,
  the two helper scripts, and drafts of the documents and this entry.

**After mentor feedback (evening)**
- My mentor found that the checks accepted wrong days, times and services, invented
  exceptions, and swapped source and exception groups.
- Fixed these and added mutation tests, malformed-contract tests and the mentor's cases.
- Broken contracts missed by the checks: 169 of 781 before, 0 of 781 after. The checks were
  written for these same requests, so this does not show how they do on new ones.
- Also found and fixed: a contract listing the same exception twice was accepted.
- `python -m unittest -v`: 28 tests ran, all passed (16 before).
- `python run.py`: 3/3. `python run.py --cases dev_v1.json`: still 25/40.
- Still missed: "barred", "off limits", an unknown group next to a known one, and
  conditions such as "if they have a pass". See `docs/known-failures.md`.
- AI assistance: Claude wrote these fixes and tests (`src/when.py`, `src/checks.py`,
  `src/schema.py`, `src/workflow.py`, `tests/`) and updated the documents.
- My verification: I ran `python -m unittest -v` myself (28 tests, OK) and opened
  `tests/test_mutations.py` to look at the mutation tests.

**Next (28 December)**
- Connect Qwen2.5-1.5B and Gemma-2-2B and write the scoring script.

### 27 December 2026, second mentor review (late evening)

**Mentor's result**
- The mentor reran commit fff8dfd: 28 tests passed, 31 valid contracts passed, 25/40 unchanged.
- Three gaps remained in the checks: an added condition, a known group with an unknown
  group, and denial wording such as "off limits".

**Done**
- The checks now refer any request with a word outside a fixed list, and any request with
  more than one denial word or no action word.
- Saved the mentor's three examples, similar ones and valid controls in
  `tests/test_unsupported.py`. They failed on the old checks and pass now.
- Tried to break the new checks before uploading and found five more flaws: words in
  another script were ignored, "No, allow guests", "must use" read as permission, access
  "from" the portal, and "can still not". Each one is fixed and has a test.
- `python -m unittest -v`: 39 tests ran, all passed. Development result is still 25/40.
- Mutations missed: still 0 of 781. These are changed copies of 31 valid contracts, not
  781 independent requests.
- Cost: in a quick trial of 10 new, clear requests, 4 were refused.

**Corrections**
- My email said 20 assisted requests. The correct number is 33 of 40.
- README no longer says the baseline is safe. It says no wrong acceptance was observed on
  the 40 development requests.

**AI assistance**
- Claude wrote this fix (`src/checks.py`), the new tests, the trial requests, the document
  changes and this entry, and found the five extra flaws.
- My verification: I ran the tests myself after the first fix and they passed. The five
  extra fixes were made after that run.

## 28 December 2026

**From last night**
- I ran all 39 tests myself on commit 8741d7d on the night of 27 December. All passed.

**My prediction, made after the run started and before seeing any result**
- "I think Gemma will get more right because it is fast, and the hardest category is simple allow."

**Done**
- Connected Qwen2.5-1.5B and Gemma-2-2B through Ollama 0.40.26, one at a time.
- Ran both on the 40 development requests and saved every raw answer.
- Compared the parser and both models without and with the same checks.

**Commands and actual results**
- `python run_models.py`, then `python score.py`:

| System | Right, no checks | Right, with checks | Wrong accepted, no checks | Wrong accepted, with checks | False referrals, with checks |
| --- | --- | --- | --- | --- | --- |
| Parser | 23/40 | 25/40 | 2/40 | 0/40 | 15/30 |
| Qwen2.5-1.5B | 31/40 | 37/40 | 9/40 | 0/40 | 3/30 |
| Gemma-2-2B | 26/40 | 35/40 | 13/40 | 0/40 | 5/30 |

- Malformed JSON: 0 of 40 for both models.
- Median time per request: Qwen 4.8 s, Gemma 13.9 s. Memory: 1.1 GB and 1.8 GB.
- Settings: temperature 0, seed 42, context 2048, at most 300 output tokens. Digests,
  quantization and the prompt are saved in the `outputs/raw_...` files.
- `python -m unittest -v`: I ran all 46 tests myself. All passed.

**What I saw**
- My prediction was wrong. Qwen got 2 more right than Gemma and was faster. Without the checks
  the hardest category was unknown names: Qwen 1 of 5, Gemma 0 of 5.
- Both models got "3:30 pm for 90 minutes" wrong, and Gemma invented a group and times for
  "Give them access to the server tomorrow". The checks stopped these.

**Why I think this happened**
- I think the models accepted unknown names such as "x-gen lab" because they try to make
  predictions.

**Limits**
- These are development requests, and the checks were written using them. 0 wrong accepted
  is not proof of safety. The reserved requests are the fair test.
- The checks read the request themselves, so part of the improvement comes from the checks
  and not from the models.
- Times are approximate. The laptop showed battery power around the start and charging by the end.

**Correction**
- The raw files first saved the finish time under the name "started". The name was corrected
  to "finished". The answers and times were not changed.

**AI assistance**
- Claude wrote `src/models.py`, `run_models.py`, `score.py`, `tests/test_models.py` and the
  prompt, changed `src/workflow.py`, updated the documents and drafted this entry. The
  prediction is mine.

**Next (29 December)**
- Write the 80 reserved requests and their expected answers.
- Find a second person to check the labels by 30 December.

## 29 December 2026

**Mentor's result (review of commit c916364)**
- The mentor reran the 46 tests and the scoring of the saved answers. Both matched.
- One meaning error remained: "Do guests need the library portal" passed as an allow rule.
- The mentor also asked for clearer metric names, the saved trial, better run records and the
  original AI assistance wording.

**Done**
- Questions are now accepted only when they ask for permission. The rule is in
  `docs/architecture.md`. The new tests failed on the old checks and pass now.
- Tried other questions before uploading. "Could guests need ..." and "Do please guests need
  ..." still passed, so both were fixed and have tests.
- "Guests do not need ..." was also passing as a deny rule. It is now referred.
- `score.py` now says "schema only" and "schema plus semantic checks", and counts replies
  that are not JSON, translator referrals, schema failures and semantic referrals separately.
- Saved the ten trial requests with their expected contracts, decisions and reasons.
- Later model runs will save the start, finish, hardware, power source and peak memory, and
  cannot overwrite saved answers. The two raw files from 28 December are unchanged.

**Commands and actual results**
- `python -m unittest`: 57 tests ran, all passed (46 before).
- `python score.py`: the same results as on 28 December. Schema failures: Qwen 3 of 40,
  Gemma 2 of 40.
- `python run_trial.py`: 4 of 10 clear requests refused, the same as on 27 December.

**Correction**
- Commit d53694c changed two parts of the 28 December entry: the AI assistance heading and
  wording, and my prediction. Both are back to the original text.

**AI assistance**
- Claude wrote the question rule (`src/checks.py`), `src/machine.py`, `run_trial.py`,
  `tests/test_questions.py`, the changes to `score.py`, `run_models.py` and
  `tests/test_models.py`, the document changes and this entry. Claude also wrote the ten
  trial requests on 27 December.
- My verification: I ran `python -m unittest` myself on 29 December. All 57 tests passed.
