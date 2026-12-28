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
- Any word outside a fixed list causes a referral. In a quick trial of 10 new, clear
  requests, 4 were refused, for example "Make the library portal available to guests".
- Allowed words used in an unexpected way can still be misread. A question such as "Do
  guests need the library portal" can pass as an allow rule, and "in the final year" can
  be read as part of a group name.
- A window that crosses midnight, such as 22:00-02:00, is referred.

## Limits of the data

- Controlled requests were written to fit the parser, so 20/20 is expected.
- 33 of the 40 requests were generated with Claude, so they may be less varied than
  real requests.
- The 781 mutations are changed copies of 31 valid contracts, not 781 independent
  requests. The checks were written for the same requests, so catching all of them does
  not show how the checks do on new requests. Only the reserved requests can show that.
- Expected answers have not been checked by a second person yet (planned by 30 December).

## Model failures (28 December 2026)

Before the checks, Qwen accepted 9 wrong contracts and Gemma 13. The checks stopped all of
them. Every raw answer is in `outputs/raw_*_dev_v1.json`.

- Both models usually accepted names that are not in the directory, such as "x-gen lab".
- Both got the end time wrong for "3:30 pm for 90 minutes".
- Both got the days wrong for "weekdays except Wednesday".
- Qwen answered deny to "Can guests use the library portal on Saturday...?".
- Gemma invented a group and times for "Give them access to the server tomorrow".
- After the checks, Qwen still refused 3 of 30 clear requests and Gemma 5 of 30.

## Not done yet

- The 80 reserved requests are not written.
