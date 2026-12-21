# Evaluation results

The full official 20-question Unit 4 set was executed through the local model.
Seven targeted reruns followed authenticated attachment recovery and protocol fixes.
No official submission was sent. Accuracy and certification eligibility are unknown.

| Final operational outcome | Tasks |
| --- | ---: |
| Model returned answer text | 7 |
| Abstained / insufficient evidence | 10 |
| Invalid output | 3 |
| Total genuinely attempted | 20 |

**Seven returned answers does not mean seven correct answers or 35% accuracy.**
Returned text still includes unsupported or placeholder-like content. Invalid outputs
include unexecuted tool protocol and an echoed answer template. This evaluation is
not ready for a certification claim or an unreviewed submission.

The latest record per task totals 72 model calls and 2,497.970 seconds. The complete
v2 attempt log contains 27 attempts, 92 model calls and 3,185.377 seconds, including
superseded reruns. Readiness probes and an earlier interrupted four-task baseline
are outside these totals. The final dataset is a mixture of preserved original
attempts and explicit targeted reruns, not a fresh run of every task on final HEAD.

All five authorized attachments are now present privately. The three previously
missing files were downloaded through the authenticated Hugging Face SDK using
only their exact attachment paths. No dataset answer labels were retrieved.
Both recovered audio tasks used local faster-whisper tiny.en CPU transcription;
one also used deterministic text reversal. The chess image task attempted the
image tool and abstained because no vision model is configured.

## Improvements and validation

- Exact deterministic tool references fixed the observed synthetic reversal error.
- Whitelisted plain-text/JSON tool requests are recovered instead of submitted as text.
- Successful factual source references can accompany literal answers without copying entire sources.
- Refusals are classified as abstentions. Historical outputs were validated offline
  with raw text preserved; this validation is not counted as new inference.
- The runner checkpoints all attempts, supports explicit targeted reruns, and
  genuinely invokes the model even when an attachment is unavailable.
- Local suite: **41 passed, 4 opt-in network tests skipped**.
- Core plus installed audio environment: `pip check` found no broken requirements.
- Python compilation passed. Recent GitHub Actions runs passed.
- Synthetic live-model checks improved from 2/3 to 3/3. These are separate from
  GAIA performance; see smoke-initial.json and smoke-improved.json.

## Reproducibility and privacy

Inference used official Qwen3-4B-Q4_K_M GGUF through a loopback llama.cpp CPU
server. The model SHA256 was verified; see model-integrity.json. Dependencies,
setup and architecture are documented in the README and docs directory.

Private review artifacts are under `runs/gaia-full-v2/`: review.md, results.json,
attempts.jsonl, questions.json, candidate-submission.json and submission-review.json.
They contain gated task material and must not be published. Original outputs are
preserved in private backups and raw_answer fields. Public gaia-operational.json
contains aggregate counts only. `.gitignore` excludes credentials, runtime,
attachments and private evaluation folders; the public source audit found no secrets.

GitHub is canonical; the free Hugging Face Static Space mirrors the tracked source.
The static page does not host inference. Its extra initial style.css is unrelated
to canonical source. Use scripts/verify-mirror.py for pinned, byte-level comparison.
The local HF token can read the dataset but lacks source write permission; source
synchronization used the existing authenticated browser session instead.

## Limitations and certification

The small CPU model is unreliable on multi-hop research and exact formatting.
Search/retrieval errors, limited context, transcription mistakes and unsupported
visual/video tasks remain. No visual model or video-frame processing is configured.
Python attachments are read as source rather than executed. Successful tool calls
and cited source identifiers do not establish factual correctness.

No paid inference, hosting, credits, subscription or hardware upgrade was enabled.
Additional project expenditure: **KES 0**. Existing internet and CPU electricity
are not metered by this project.

No official score or certificate has been earned. The exact private candidate is
for review only and includes unresolved outputs. Explicit user approval is still
required before any scoring/leaderboard POST. Free Static-source acceptance has
not been verified by an official submission; see certification.md. If payment
becomes mandatory, stop before that stage.
