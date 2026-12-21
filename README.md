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

Current evidence: 41 unit tests passed; four opt-in network tests skipped. The initial real-model synthetic checks
scored 2/3; exact tool-result references improved the follow-up run to 3/3.
Both runs are documented separately from GAIA benchmark performance.
The complete 20-task local GAIA evaluation and seven targeted reruns produced
7 returned answers, 10 abstentions and 3 invalid outputs after validation.
These counts are not accuracy; returned answers still require evidence review.
All five attachments are available privately. Both audio attachments were processed
with local Whisper. No official score or certificate is claimed.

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
