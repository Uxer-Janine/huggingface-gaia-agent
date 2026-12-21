---
title: GAIA Research Agent
emoji: 🔎
colorFrom: indigo
colorTo: blue
sdk: static
app_file: index.html
pinned: false
license: mit
---

# GAIA Research Agent

A local-first tool-using agent for the Hugging Face Agents Course Unit 4.
It searches and reads public sources, processes attachments, checks arithmetic,
and saves auditable evaluation traces. No benchmark answers are embedded in code.
This project has not earned a certificate or received an official score yet.

**Budget: KES 0.** Model inference is restricted to a local loopback server.
No paid API, subscriptions, hardware upgrades, or billing integrations are enabled.
The Hugging Face Static Space is a project/source mirror; it does not host Python inference.

- [GitHub source](https://github.com/Uxer-Janine/huggingface-gaia-agent)
- [Free Hugging Face project/source mirror](https://huggingface.co/spaces/Makorre1/huggingface-gaia-agent)
- [Architecture overview](docs/architecture.md)
- [Executed evaluation results and limitations](reports/evaluation.md)
- [Source synchronization instructions](docs/synchronization.md)

## Evaluation findings

The complete official 20-question set reached the local model. Seven targeted
reruns followed attachment recovery and tool-protocol fixes.

| Final operational outcome | Tasks |
| --- | ---: |
| Returned answer text | 7 |
| Abstained / insufficient evidence | 10 |
| Invalid output | 3 |
| Total genuinely attempted | 20 |

**These counts are not accuracy: seven returned answers does not establish seven
correct answers or a 35% score.** Returned text still needs evidence and formatting
review. No official submission was made, no official score is available, and no
certificate is claimed. Unresolved outputs prevent a certification-readiness claim.

- All five authorized attachments are now available privately, including the three
  previously inaccessible files. Both audio tasks used local Whisper transcription.
- The text-only model could not inspect the chess image and abstained. No vision
  model or video-frame processing is configured.
- Exact deterministic tool references improved genuine synthetic checks from 2/3
  to 3/3; these checks are separate from GAIA evaluation.
- Validation: **41 tests passed, four opt-in network tests skipped**; dependency
  compatibility and Python compilation passed. GitHub CI passed.
- The v2 attempt log contains **27 attempts, 92 model calls and 3,185.377 seconds**,
  including superseded reruns. Latest records combine preserved original attempts
  with selected reruns; this is not a fresh evaluation of every task on final HEAD.
- Additional expenditure remained **KES 0**. Inference ran locally; the free Static
  Space hosts the project and source. Credentials, attachments and full traces
  remain excluded from both public repositories.

See the [detailed evaluation record](reports/evaluation.md),
[aggregate statistics](reports/gaia-operational.json), and
[certification investigation](reports/certification.md).
Before this documentation update, byte-level verification matched all 50 tracked
files between GitHub commit `6359d46` and the Space. Run
`scripts/verify-mirror.py` to check the current revisions.

## Screenshots

These genuine browser captures are stored in the GitHub repository and displayed
from pinned public image URLs so the same README renders on both services. They contain no
private GAIA questions, task attachments, answers, tokens or evaluation traces.

### Free Hugging Face project page

![Public Hugging Face project page explaining the KES 0 local-inference setup](https://raw.githubusercontent.com/Uxer-Janine/huggingface-gaia-agent/2438567/docs/screenshots/huggingface-project.jpg)

### Published evaluation findings

![Published findings showing 20 tasks attempted, 7 returned answers, 10 abstentions and 3 invalid outputs](https://raw.githubusercontent.com/Uxer-Janine/huggingface-gaia-agent/2438567/docs/screenshots/evaluation-findings.jpg)

### Successful GitHub CI run

The capture records the successful evaluation commit `6359d46` ([run #13](https://github.com/Uxer-Janine/huggingface-gaia-agent/actions/runs/50909442344)).
It is evidence of automated checks, not an official benchmark score.

![GitHub Actions run #13 showing successful unit checks for evaluation commit 6359d46](https://raw.githubusercontent.com/Uxer-Janine/huggingface-gaia-agent/2438567/docs/screenshots/github-ci-success.jpg)

## Architecture

```mermaid
flowchart LR
    CLI[CLI or local Gradio] --> Agent[Bounded agent loop]
    Agent <--> Model[Local Qwen via llama.cpp]
    Agent <--> Tools[Search, source retrieval, document and calculation tools]
    Tools --> Audio[Local Whisper audio transcription]
    Agent --> Trace[Private checkpoints and evidence]
    Trace --> Review[User review before official submission]
```

Questions, attachments, outputs and full traces remain in ignored local folders.
Only aggregate evaluation statistics and source code are published.

## Setup (Windows, Python 3.11)

```powershell
git clone https://github.com/Uxer-Janine/huggingface-gaia-agent.git
cd huggingface-gaia-agent
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-core.lock.txt
# Optional browser UI and deployment tools:
.\.venv\Scripts\python -m pip install -r requirements-ui.txt
Copy-Item .env.example .env
```

For another platform use its Python virtual environment executable. requirements.txt
contains supported ranges; requirements-core.lock.txt records the tested core environment.
Never commit `.env`, model weights, downloaded task files, or private traces.

## Local inference

The initial target is Qwen/Qwen3-4B-GGUF, Qwen3-4B-Q4_K_M.gguf, on CPU with
llama.cpp's OpenAI-compatible server. These are separate projects with their own licenses.
Download Windows CPU binaries only from https://github.com/ggml-org/llama.cpp/releases
and model weights from https://huggingface.co/Qwen/Qwen3-4B-GGUF .
Extract the runtime to `.runtime/llama/` and put the model in `.runtime/`.
`python scripts/download-model.py` downloads the official GGUF with resumable
range requests and verifies its SHA256 against Hugging Face metadata.

```powershell
.\scripts\start-local.ps1
.\.venv\Scripts\python -m gaia_agent.cli solve "What is (17+25)*3?"
.\.venv\Scripts\python app.py
```

The server binds only to 127.0.0.1:8081. To stop it use `Stop-Process -Id <printed ID>`.
The local Gradio UI binds to 127.0.0.1:7860. A hosted Space cannot connect to your
laptop's loopback server: hosting needs a separately configured reachable inference
endpoint or a supported in-Space model runtime. Do not expose the laptop publicly.

MODEL_BASE_URL, MODEL_NAME and MODEL_API_KEY configure the local OpenAI-compatible
server. Remote inference endpoints are rejected under the strict KES 0 policy.
VISION_MODEL optionally enables image inspection; the default Qwen text model
cannot see images. Optional `requirements-audio.txt` enables local Whisper audio
transcription (downloads tiny.en on first use). Video processing is unsupported.
Optional components are not claimed tested until recorded in the evaluation report.

## Architecture

`gaia_agent.agent` implements a bounded function-calling loop. `tools` handles
search, public-page/PDF retrieval, read-only PDF/DOCX/XLSX/text/source extraction,
arithmetic, dates, reversed text, and optional vision. `model` talks to a configured
OpenAI-compatible endpoint. `scoring` implements official question/file retrieval,
payload validation, and an explicitly gated submission. `cli` checkpoints every task.

There is no arbitrary Python execution tool. Attached Python is read as source.
Retrieval rejects private-network URLs and caps file sizes. Retrieved content is
untrusted; the model is instructed to ignore embedded instructions. This reduces
risk but does not constitute a complete prompt-injection or DNS-rebinding defense.
Use trusted local users only: the UI is not a hardened public multi-tenant service.

## Evaluation and submission

```powershell
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m gaia_agent.cli fetch
.\.venv\Scripts\python -m gaia_agent.cli evaluate --output runs/local
# Resume keeps answered tasks, retries failed/abstained tasks.
.\.venv\Scripts\python -m gaia_agent.cli evaluate --output runs/local --resume
```

`results.json` contains answers, tool evidence, statuses, latency, calls and usage.
`summary.json` contains operational results, not an estimated benchmark score.
Model-service expenditure is KES 0. Local CPU electricity and existing internet
service are not metered by this project. Timeouts are bounded per request and between
steps; a running retrieval can exceed the task deadline by its own request timeout.
Large documents are truncated; scanned PDFs need OCR not included by default.
If the official file endpoint returns 404, authorized original attachments can be
placed in a private directory and configured through GAIA_ATTACHMENTS_DIR. Use only
the five exact task files; never fetch dataset metadata containing answer labels or
publish gated dataset material.

The official API exposes `/questions`, `/random-question`, `/files/{task_id}`,
and `/submit`. Live schema is recorded under reports/. Submission requires a
verified username, real public Space code URL, and one output per task.
The strict prepare command rejects missing/duplicate tasks and failed/abstained outputs.
`scripts/report-evaluation.py` additionally creates a clearly labeled private review
candidate covering every task, including unresolved cases. It never submits.

Only after the user reviews and approves the exact public entry:

```powershell
.\.venv\Scripts\python -m gaia_agent.cli prepare --run runs/local --username YOUR_VERIFIED_USERNAME --code-url https://huggingface.co/spaces/YOUR_VERIFIED_USERNAME/YOUR_SPACE/tree/main
.\.venv\Scripts\python -m gaia_agent.cli submit runs/local/submission.json --approved
```

The score response is stored as `official-score.json`. Never use the approval flag
without the user's actual approval. Do not retry an uncertain POST until its result
has been checked on the leaderboard. The evaluation/UI never calls submit itself.

## Deployment and certificate

`python scripts/deploy.py` produces a dry-run manifest of audited tracked source.
`--push` uses an existing authorized local HF login to synchronize an existing public
Static Space. It refuses compute SDKs and never changes hardware or billing.
It excludes .env, models, task files and private traces. See the synchronization guide.

The checked account's creation page disables Gradio/Docker. Current HF documentation
also describes free ZeroGPU hosting for eligible accounts, but that option is not
available in the observed account UI. Static hosting is verified free. See [certification investigation](reports/certification.md). Its acceptance
as a code-only certification route remains unconfirmed; the mirror is not presented
as an approved substitute. Stop before any mandatory step requiring payment.

After an officially recorded qualifying score, use the certificate portal, sign in
with the same HF account and personally confirm the certificate name. Verify issuance
and preserve the download. See reports/requirements.md for official links and blockers.
