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
