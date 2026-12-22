# Evaluation results

## Subsequent targeted recovery check

Only four affected cases were rerun on revision `d40e803`: **2 returned supported
answers and 2 remained invalid**. Spreadsheet header/type preflight and local-only
tool routing fixed the selected-column calculation; decoded-instruction recovery
also succeeded. Role selection and statistical evidence recovery still failed.
Rejected histories are rebuilt using successful observations; repeated identical
validation failures stop early. Tests: **58 passed, 4 network tests skipped**.
See [targeted aggregate results](recovery-targeted.json). No new full-set score
is implied, and no official submission was made. Additional expenditure: KES 0.

## Latest validation rerun

The final source revision `3ae6a73` ran six targeted cases and then a **fresh full
20-question evaluation**. Neither stage received reviewer answers or reused prior
answer outputs. Both used local Qwen3-4B CPU inference, 10 steps and 420 seconds per
task. No official submission was sent. Additional service expenditure: **KES 0**.

| Operational outcome | Targeted six | Fresh full set |
| --- | ---: | ---: |
| Returned answer text | 4 | 6 |
| Abstained | 2 | 9 |
| Invalid output | 0 | 3 |
| Timed out | 0 | 2 |
| Total genuinely attempted | 6 | 20 |

**Returned text is not a correctness score.** Targeted evidence review found two
outputs matching previously verified reviewer proposals, one ingredient-list
wording issue, one incorrect factual answer and two abstentions. On the fresh full
run, only one output matched among the seven previously reviewed cases. Other
returned answers have not all been independently verified. The model remains
unreliable and this is not a certification-ready result.

The fresh full run made 103 model calls in 3,255.423 seconds and recorded 29
validation rejections. All five authorized attachments were available. Exact
aggregate counts and settings are in [gaia-validation-operational.json](gaia-validation-operational.json).

## Implemented fixes and checks

- Explicit result-copy contract: nonempty answers are never silently overwritten.
  Conflicting answer/reference pairs are rejected; empty text intentionally copies
  an eligible deterministic result. Rejected candidates cannot escape as answers.
- Validation checks list ordering, numeric precision, identifier shape, source
  support, explicit metadata roles and spreadsheet column selections.
- Added deterministic sorting, audited spreadsheet totals and actual source-link
  extraction. Spreadsheet selection errors expose available headers.
- Core suite: **54 passed, 4 opt-in network tests skipped**. Compilation passed.
  The aggregate-report privacy regression also passed after reporting changes.
- No benchmark answers, reviewer correction lists or task IDs are embedded in the
  agent. Credentials, private task files, answers and traces remain ignored.

These checks are necessary constraints, not a proof of factual correctness. The
model sometimes repeated rejected final calls, guessed spreadsheet category names
instead of headers, omitted source descriptors, or supplied unsupported comparisons.
Stricter checks also caused regressions when the model failed to recover. Source
failures, CPU timeouts and missing visual/video capabilities remain limitations.

## Records and prior runs

Private final artifacts are in `runs/gaia-validation-full-v2/`: final-review.md,
review.md, results.json, attempts.jsonl, questions.json, candidate-submission.json
and submission-review.json. Targeted records are in `runs/gaia-validation-six-v2/`.
The exact proposed entry contains unresolved outputs and is for user review only.

An earlier diagnostic six-case run exposed header-discovery problems; its initial
full-run start was interrupted and is not counted as a completed evaluation. Both
final stages then restarted on the same frozen revision. No best-of answer merging
or offline correction of the final model outputs occurred.

The historical pre-validation run remains separately documented in
[gaia-operational.json](gaia-operational.json): 7 returned answers, 10 abstentions
and 3 invalid outputs after offline validation. Subsequent evidence review supported
only one of those seven as returned. Synthetic checks improved from 2/3 to 3/3;
these are not GAIA accuracy measurements. See smoke-initial.json and smoke-improved.json.

GitHub is canonical. The free Static Hugging Face Space mirrors code and reports;
README images are served from pinned public GitHub assets. It hosts no inference.
No paid credits, hardware, hosting or subscriptions were enabled. Existing internet
and electricity are not metered. No official score or certificate is claimed.
Explicit user approval remains required before any scoring/leaderboard POST.
