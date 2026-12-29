# Architecture and contract schema

A request passes through one translator, a schema check and semantic checks. If any step fails, the
request is referred to a person with a reason. Nothing is guessed.

```mermaid
flowchart TD
    A[English request] --> B[Translator: parser or local model]
    B -->|contract| C{Schema valid?}
    B -->|cannot translate| R[REFER with reason]
    C -->|yes| D{Names exist, service correct, start before end?}
    C -->|no| R
    D -->|yes| E{Contract matches the action, groups, place, days and times in the request?}
    D -->|no| R
    E -->|yes| F[ACCEPT with contract]
    E -->|no| R
```

If a contract fails both the name or time check and the wording check, all the
reasons are reported together.

## Files

| File | Responsibility |
| --- | --- |
| `src/baseline.py` | Turns a request into a contract using one fixed grammar |
| `src/schema.py` | Checks that the contract has the right fields and formats |
| `src/checks.py` | Checks that the contract makes sense and matches the request |
| `src/when.py` | Reads the days and times in a request, or says they are unclear |
| `src/machine.py` | Records the hardware, power source and peak memory of a model run |
| `src/workflow.py` | Runs the steps in order and returns ACCEPT or REFER |
| `run.py` | Runs saved cases, compares them with expected answers, saves results |
| `src/models.py` | Sends the request to a local model and reads its reply |
| `run_models.py` | Runs both models and saves the raw answers |
| `score.py` | Scores all three systems against the expected answers |

Qwen2.5-1.5B and Gemma-2-2B are two more translators. They replace only the translator
step, so all three systems go through the same checks. A reply must be one JSON object; a
code fence around it is removed and nothing else is repaired.

## Contract fields

| Field | Type | Allowed values |
| --- | --- | --- |
| `action` | text | `allow` or `deny` |
| `source_group` | text | A group in `directory.json` |
| `destination` | text | A destination in `directory.json` |
| `service` | text | Taken from the directory: `https` or `ssh` |
| `days` | list | One or more of `Mon Tue Wed Thu Fri Sat Sun`, no repeats |
| `start_time` | text | `HH:MM`, 24-hour |
| `end_time` | text | `HH:MM`, 24-hour, later than `start_time` |
| `exceptions` | list | Groups in `directory.json`, or empty |

The schema checks the format. The semantic checks confirm that names are in the
directory and that the times are in order.

## Result format

```json
{
  "decision": "ACCEPT",
  "contract": {
    "action": "allow",
    "source_group": "CSE students",
    "destination": "library portal",
    "service": "https",
    "days": ["Mon"],
    "start_time": "09:00",
    "end_time": "17:00",
    "exceptions": []
  },
  "reasons": []
}
```

For REFER, `contract` is `null` and `reasons` has at least one entry.

## Baseline grammar

```
ACTION GROUP to reach [the] DESTINATION, DAYS HH:MM-HH:MM[, except [the] GROUP]

ACTION = Allow | Deny | Block | Do not allow
DAYS   = one day name | weekdays | weekdays except one day name
```

Capital letters and extra spaces do not matter. Anything else is referred as
`outside_grammar`.

## Referral reasons

| Reason | Meaning |
| --- | --- |
| `outside_grammar` | The sentence does not fit the grammar |
| `schema: ...` | A field is missing or has the wrong format |
| `unknown_group`, `unknown_destination`, `unknown_exception` | The name is not in the directory |
| `start_not_before_end` | The start time is the same as or later than the end time |
| `action_mismatch` | Denial words in the request do not match the action |
| `action_unclear` | The action cannot be read safely, such as two denial words, "No, allow guests", "must use" or "do not need" |
| `question_unclear` | The request asks about access instead of requesting it |
| `unsupported_wording` | The request has a word outside the allowed list in `src/checks.py` |
| `wrong_service` | The service is not the one the directory gives for the destination |
| `service_mismatch` | The request names a different service |
| `days_mismatch`, `time_mismatch` | The contract has different days or times from the request |
| `days_unclear`, `time_unclear` | The days or times in the request cannot be read safely |
| `wrong_role` | A main group is used as an exception, or the reverse |
| `exception_not_in_request` | The contract has an exception the request does not make |
| `exception_unclear` | The request has an exception or a second rule that cannot be read safely |
| `destination_left_out` | The request mentions a second destination |
| `name_not_in_request` | The contract contains a name the request does not mention |
| `group_left_out` | The request mentions a group that the contract leaves out |

## Design decisions

- **Refer instead of guessing.** A wrong contract that looks valid is the most
  harmful result, so uncertain requests go to a person.
- **Same checks for every system.** This keeps the comparison fair and lets the
  effect of the checks be measured separately.
- **No randomness in the baseline.** The same input always gives the same output.
- **Standard library only.** The project can be run without installing packages.

## Permission or question

A question is accepted only when it asks for permission:

| Wording | Result |
| --- | --- |
| "Can / Could / May GUESTS use ..." | Treated as a request to allow |
| "Can / Could we ...", "Can / Could / Will / Would you ..." | Treated as a request |
| "Do / Does / Is / Are / Should / Must / Will / Would GUESTS ..." | Referred |
| "Should / Do we ...", "Do / Are / Should you ..." | Referred |
| "Can't GUESTS ...", "Don't GUESTS ...", "Can GUESTS not ..." | Referred |
| "Who can ..." | Referred |
| "Could GUESTS need ...", "GUESTS may need ..." | Referred |
| Any other sentence with a question mark | Referred |

GUESTS stands for any group or destination in the directory. "Can guests use ..." could
also be a question for information. It is treated as a request because the expected answer
of `dev-simple_allow-5` was written that way before any system was run.

## What the checks read for themselves

The checks read the action, groups, place, days and times from the request again, using
fixed rules. So a better score after the checks comes partly from this second reading,
not only from the translator. Results must report both parts separately.

| Part | What the checks read again |
| --- | --- |
| Action | Denial words, allowing words and questions |
| Groups and place | Directory names, and which groups are exceptions |
| Days and times | Everything, using `src/when.py` |
| Other words | Any word outside the fixed list |

This makes the checks a second, strict reader, and not only a validator. All three systems
get the same request, directory and checks. The models also see three examples in their
prompt, and the parser has its fixed grammar instead.

## Limits of the checks

- They are word and pattern rules, not complete semantic verification.
- Any word outside a fixed list causes a referral. This stops conditions, unknown groups
  and unlisted denial words, but it also refuses some clear requests, such as "Make the
  library portal available to guests".
- Days and times in unusual wording are referred, even when a person would understand.
- Allowed words used in an unexpected way can still be misread.
- A name must use the directory's words. "Library" alone does not match
  "library portal".
- A window that crosses midnight, such as 22:00-02:00, is referred.
