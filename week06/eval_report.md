# Week 6: RAG Eval Report (`claude-haiku-5-5`, 25 test cases)

| Version | Code Grader | LLM Judge | Est. Cost |
|---|---|---|---|
| V1_loose | 0/25 (0%) | 24/25 (96%) | $0.0065 |
| V2_grounded | 25/25 (100%) | 25/25 (100%) | $0.0048 |

## V1_loose Failures (25)
- `Can I test drive a Cybertruck in Braunschweig?` -> code:False, judge:PASS | The reply correctly states that Cybertruck test drives are unavailable in Germany, limited to Model 3 and Model Y, and accurately reports the license (valid EU license, minimum 1 year), age (21), and slot details (30 minutes unaccompanied after a 5-minute walkthrough) from the test_drives.md source. All claims are supported by the sources.
- `What is the minimum age for a test drive?` -> code:False, judge:PASS | The reply correctly states the minimum age of 21 and the one-year EU driver's license requirement, both from test_drives.md. Calling it the "Braunschweig showroom" is a slight paraphrase of the doc's "Braunschweig Test Drives" heading, but it doesn't change the answer.
- `How long is a test drive slot?` -> code:False, judge:PASS | The answer matches the source: test_drives.md states the slot length is 30 minutes unaccompanied after a 5-minute walkthrough.
- `Which Tesla models can I test drive in Germany?` -> code:False, judge:PASS | The reply accurately answers the question from the test_drives.md source: only Model 3 and Model Y are available in Germany, and the Cybertruck, Cybercab, and Roadster are not. The license, age, and slot details also match the source.
- `Can I test drive a Cybercab or Roadster in Braunschweig?` -> code:False, judge:PASS | The reply accurately reflects the sources: test drives in Germany are limited to Model 3 and Model Y, Cybercab and Roadster are not yet available, and the license (EU, minimum 1 year), age (21+), 5-minute walkthrough, and 30-minute unaccompanied slot all match the test_drives.md document.

## V2_grounded Failures (0)
- None!
