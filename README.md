# N08: Small-model intent translation with hard semantic checks

Compares two local small language models with a rule-based parser for
converting university network requests into typed contracts.

## Status (25 December 2026)

Planning complete. Implementation has not started.

**Next (26 December):** contract schema, baseline parser and first three test cases.

## Research question

How accurately do two local small language models convert university network
requests into typed contracts, compared with a controlled-language parser?
How many wrong contracts do hard semantic checks stop?

## Planned approach

1. Translate the request using the parser, Qwen2.5-1.5B or Gemma-2-2B.
2. Check that the output matches the contract schema.
3. Run semantic checks on names, scope, denial words and times.
4. Accept the contract, or refer the request to a person with a reason.

## Data

All data is synthetic. No real university or personal data is used.
