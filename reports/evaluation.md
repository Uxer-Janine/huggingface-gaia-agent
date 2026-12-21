# Evaluation record

## Executed checks

- Core virtual environment installed successfully on Python 3.11.7, Windows.
- `python -m pytest -q`: 26 passed, 4 opt-in network tests skipped.

Follow-up development check: 30 tests passed, 4 network checks skipped. Added
regressions for exact tool-result references and missing-attachment inference.
- `python -m pip check`: no broken requirements in the core environment.
- `python -m compileall -q gaia_agent scripts app.py`: passed.
- Live integration suite: 3 passed, 1 failed. The failed test is the official
  spreadsheet attachment endpoint returning 404, not a local parser failure.
- Separate probes confirmed all five official file endpoints return 404.
- Official schema and all 20 question records fetched successfully.
- Web search and public HTML retrieval passed live integration checks.
- Synthetic XLSX and DOCX fixtures parsed successfully.
- Tool orchestration tests use deterministic fake model responses, not genuine
  model inference. They prove control flow, not benchmark capability.

## Current inference status

Portable llama.cpp Windows CPU executable runs and reports build 13559.
The official Qwen3-4B-Q4_K_M GGUF download completed and its SHA256 matched the
repository's LFS metadata (see model-integrity.json). The CPU model loaded and
completed genuine local tool calls. Initial synthetic checks:

| Task | Tool result | Model's final output | Result |
| --- | --- | --- | --- |
| `(17+25)*3` | `126` | `126` | Passed |
| Reverse `abcde` | `edcba` | `cbaed` | Failed |
| Days from 2024-02-28 to 2024-03-01 | `2` | `2` | Passed |

Initial result: 2/3 synthetic tasks correct, all three used the intended tool.
These are not GAIA questions and this is not an official benchmark score. The
reversal error demonstrates that correct tool execution alone does not ensure
faithful final answers. Initial traces are in smoke-initial.json. Full GAIA
evaluation and any improvement claims remain pending.

The follow-up live synthetic run completed 3/3 correctly, with genuine model/tool
execution on all three tasks. Exact tool-result references corrected the observed
reversal inconsistency without embedding a benchmark answer. See smoke-improved.json.
This remains a synthetic check, not a GAIA accuracy result.

## Public source and deployment

Source: https://github.com/Uxer-Janine/huggingface-gaia-agent

Code has been pushed and independently observed in the browser. Both initial
GitHub Actions runs completed successfully. Gradio 6.34.0 installed and the local
UI returned HTTP 200; its question, attachment, solve, answer and trace controls
were independently verified in Chrome. Dependency compatibility check passed.

Hugging Face account Makorre1 is authenticated in Chrome. No public existing
Spaces were listed. Gradio/Docker creation requires a paid plan for this account.
The free public Static Space was created at
https://huggingface.co/spaces/Makorre1/huggingface-gaia-agent . All 42 tracked files
were mirrored through the web editor and compared against GitHub commit 63cb8f9:
42/42 matched byte-for-byte. The project page was independently observed running.
No paid resources
were enabled. Static/local-only certificate acceptance remains unconfirmed.

## Known blockers and limits

- User explicitly approved the GAIA dataset conditions; they were accepted for
  Makorre1. The original spreadsheet and Python files were downloaded privately
  and parsed successfully. No dataset answer metadata was retrieved.
- The audio attachment CDN URL was blocked by Chrome with ERR_BLOCKED_BY_CLIENT.
  The blocked page was preserved for a manual step; no browser protection was bypassed.
- The two remaining MP3 attachments and chess PNG still need private local copies.
- Original attachment access without authentication returned 401. The program
  supports a private folder of authorized originals; no labels are needed.
- Text-only model cannot interpret chess images; a vision backend is optional.
- Optional local audio transcription is implemented but not installed/tested yet.
- Video processing is not implemented.
- Python source attachments are read, never executed. Large documents may truncate.
- A small CPU model may fail complex multi-hop reasoning; no performance target
  is asserted before an actual official score.

## Official submission and certificate

No answers have been officially submitted. Official score: not available.
No certificate has been requested or earned. No claims of a 35% result are made.
POST /submit both scores and updates the leaderboard, so it requires the user's
final approval after reviewing outputs and a real public Space code URL.

After a qualifying score and leaderboard verification, the user must sign into
https://huggingface.co/spaces/agents-course/Unit4-Final-Certificate and confirm
the exact printed name. Certificate issuance/download must then be verified.
