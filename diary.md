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
