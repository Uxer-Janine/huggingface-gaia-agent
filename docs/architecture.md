# Architecture

The agent runs on the owner's computer. GitHub holds the canonical source; the
free Static Hugging Face Space holds the same source and a project landing page.
The Static Space runs no Python, inference, scoring jobs or paid compute.

```mermaid
flowchart LR
  UI[Local Gradio UI] --> Agent[Bounded agent loop]
  CLI[CLI evaluation runner] --> Agent
  Agent <--> Model[Local Qwen via llama.cpp]
  Agent <--> Tools[Search, retrieve, read attachments, calculate]
  Tools --> Web[Public source pages]
  CLI --> Questions[Official question and attachment API]
  CLI --> Records[Private checkpoint files]
  Records --> Review[User reviews submission]
  Review --> Submit[Explicitly approved scoring POST]
```

| Module | Responsibility |
| --- | --- |
| `agent.py` | Bounded tool loop, context compression, statuses and trace collection |
| `validation.py` | Explicit result-copy contract, requested output constraints and necessary lexical evidence checks |
| `model.py` | Local OpenAI-compatible inference, token accounting, truncation detection |
| `tools.py` | Search/retrieval, arithmetic/dates, read-only documents and optional modalities |
| `http.py` | Public URL validation, bounded downloads, read-only retries |
| `scoring.py` | Official API access, private attachment fallback, guarded submission |
| `cli.py` | Evaluation checkpoints, resume, payload preparation and CLI commands |
| `app.py` | Local question/attachment interface and trace viewer |
| `scripts/deploy.py` | Explicit source synchronization to an existing free Static Space |

The KES 0 policy currently limits model inference to loopback addresses. No
external model API, paid hosting, credits, subscription or hardware upgrade is
activated. Free public search/retrieval remains enabled.

Task files and traces remain under ignored `data/` and `runs/` directories.
The agent reads Python task files as source rather than executing arbitrary code.
Source synchronization accepts tracked project files only and excludes credentials,
runtime downloads, task data and traces. Public reports contain synthetic test
results and operational summaries, never hidden benchmark labels.

Limits: small-model reasoning reliability, bounded context, no video processing,
optional local Whisper audio transcription, no configured vision model, upstream source errors, and pending
verification of a free certification-compatible hosting route. The local UI is
intended for a trusted single user, not an untrusted public multi-tenant deployment.


## Final-answer validation

A nonempty final answer is never replaced with a different deterministic result.
Empty answer text explicitly requests copying from an eligible result; conflicting
answer/reference pairs receive a tool error and must be corrected. Failed final
candidates stay in private traces and cannot escape as accepted answers.

Validation checks requested list ordering, IOC-code shape, decimal precision,
identifier shape, placeholder echoes, explicit nominator fields when available,
and audited spreadsheet column selections. Search snippets and link lists alone
cannot serve as final-source citations. Factual responses need retrieved or
attachment observations containing their answer terms.

These are necessary checks, not proof of correctness or full semantic entailment.
For example, a country code appearing in a table does not prove it is the minimum;
a selection of spreadsheet columns may still reflect a mistaken category choice.
Human evidence review and genuine reevaluation remain necessary. No benchmark
answers, task IDs or reviewer correction lists are embedded in validation.

Spreadsheet totals now begin with traced header/type preflight. Local workbook
totals use only local tools; unsupported tool calls are rejected. Recovery rebuilds
the conversation with the original task and successful observations, dropping
rejected assistant-call history. Three identical validation failures stop the
loop as invalid output. This bounds repetition but cannot guarantee factual recovery.
