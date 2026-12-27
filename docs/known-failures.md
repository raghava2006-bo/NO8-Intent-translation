# Known failures and limits (27 December 2026)

The baseline fails 15 of the 40 development requests. All 15 use free wording, and
all are refused as `outside_grammar`. No wrong contract was accepted.

## Failed requests by category

| Category | Failed | Example |
| --- | --- | --- |
| Simple allow | 2 of 5 | Can guests use the library portal on Saturday between 10:00 and 13:00? |
| Denial | 3 of 5 | Keep robotics staff off the coding server on Thursday from 13:00 to 15:00 |
| Narrow scope | 2 of 5 | Just the e-sports club should be able to open gaming sites on Sunday between 4 pm and 6 pm |
| Exception | 3 of 5 | Let AIML students use the GPU lab on Thursday from 10:00 to 14:00, but not the final-year AIML students |
| Time limit | 2 of 5 | Open the GPU lab to robotics staff on Friday at 3:30 pm for 90 minutes |
| Recurring days | 3 of 5 | Deny AIML students access to the coding server on Monday, Tuesday and Wednesday, 10:00-12:00 |

Full results: `outputs/baseline_dev_v1.json`.

## Limits of the parser

- It reads one sentence pattern only.
- It cannot read a list of days, `am`/`pm` times or durations.
- 8 of its 10 correct referrals happened because the sentence did not fit the
  pattern, not because the parser recognised the problem.

## Limits of the checks

- These are word and pattern rules, not complete semantic verification.
- An unknown group next to a known one is missed: "Allow guests and the chess club"
  can become a contract for guests only.
- Conditions are missed, such as "if they have a pass".
- Only listed denial words are recognised. "Guests are barred from the exam server"
  and "off limits to guests" are not seen as denials.
- A window that crosses midnight, such as 22:00-02:00, is referred.

## Limits of the data

- Controlled requests were written to fit the parser, so 20/20 is expected.
- 33 of the 40 requests were generated with Claude, so they may be less varied than
  real requests.
- The checks and mutation tests use the same requests the checks were written for, so
  catching every tested mutation does not show how they do on new requests. Only the reserved requests
  can give a fair result.
- Expected answers have not been checked by a second person yet (planned by 30 December).

## Not done yet

- Qwen2.5-1.5B and Gemma-2-2B are not connected.
- The 80 reserved requests are not written.
