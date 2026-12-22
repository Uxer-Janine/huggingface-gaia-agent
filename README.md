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

**Author:** Janine Makorre

## Overview

Can an AI assistant research questions, check information from different sources, and provide reliable answers without relying on paid AI services?

I built the GAIA Research Agent as part of the Hugging Face AI Agents Course to explore this question.

The agent runs on my computer and can search for information online, read documents, perform calculations, and record the steps taken to reach an answer.

I tested it using GAIA, a benchmark designed to evaluate how well AI assistants solve complex questions using different tools.

![Public Hugging Face project page describing the free local agent](https://raw.githubusercontent.com/Uxer-Janine/huggingface-gaia-agent/2438567/docs/screenshots/huggingface-project.jpg)

*The free Hugging Face Space presents the project and source; inference runs locally.*

## Key Highlights

- Built an AI research assistant using free, locally run tools, with no additional paid service costs
- Attempted all 20 questions in the official course evaluation set
- Enabled online research, document reading, calculations, and audio transcription
- Identified strengths, weaknesses, and opportunities for improving the agent's reliability
- Kept sensitive evaluation materials private while documenting overall findings

## Problem Statement

AI assistants can generate convincing answers even when the information behind them is incomplete or inaccurate.

Some questions require more than a simple response. They involve researching different sources, analyzing documents, performing calculations, and connecting information.

This project explores whether a small, locally run AI agent can handle these tasks reliably and recognize when it does not have enough information to answer.

## Key Questions

- Can an AI agent research and answer complex questions using different tools?
- How reliably can it use information from multiple sources?
- Can it recognize when there is insufficient evidence to answer?
- What limitations arise when using a small, locally run AI model?
- Is it possible to build and evaluate such an agent without paying for AI services?

## Data

The project uses the **20-question GAIA evaluation set** provided in Unit 4 of the Hugging Face AI Agents Course.

The questions cover tasks such as online research, calculations, and working with different types of files, including documents, audio, and images.

Individual questions, attachments, and answers are kept private in accordance with the evaluation requirements.

## Methods

1. **Development:** Built an AI agent capable of using online research, document-reading, and calculation tools.
2. **Testing:** Evaluated the agent against 20 questions from the GAIA benchmark.
3. **Improvement:** Addressed problems with file access and tool usage, then repeated selected tests.
4. **Evaluation:** Recorded the responses and identified cases where the agent could not produce a usable or sufficiently supported answer.

![Successful GitHub Actions checks for evaluation commit 6359d46](https://raw.githubusercontent.com/Uxer-Janine/huggingface-gaia-agent/2438567/docs/screenshots/github-ci-success.jpg)

*Automated checks passed for [evaluation commit 6359d46](https://github.com/Uxer-Janine/huggingface-gaia-agent/actions/runs/50909442344). The local suite recorded 41 passed tests and four skipped network tests; these checks do not establish benchmark accuracy.*

## Results

### Subsequent targeted recovery check

After spreadsheet column discovery and recovery fixes, I reran only four affected
cases: **two returned answers matching the prior evidence review; two remained
invalid**. The suite passed **58 tests**, with four network tests skipped.
This is a subset check, not a new full evaluation or official score. Budget: KES 0.
See the [targeted results](https://github.com/Uxer-Janine/huggingface-gaia-agent/blob/codex/gaia-agent/reports/recovery-targeted.json).

### Latest validation rerun

After final-answer and validation fixes, I reran six failed cases and then all
20 questions on the same revised agent, without supplying reviewer corrections.

| Outcome | Targeted six | Fresh full evaluation |
| --- | ---: | ---: |
| Returned an answer | 4 | 6 |
| Insufficient evidence / unable to answer | 2 | 9 |
| Invalid response | 0 | 3 |
| Timed out | 0 | 2 |
| **Total attempted** | **6** | **20** |

The revised suite passed **54 tests**, with four opt-in network tests skipped.
The full run made 103 model calls and recorded 29 validation rejections. Returned
answers are not verified successes: the model still made factual errors and failed
to recover consistently after rejection. Only one output in the full run matched
among the seven previously reviewed cases. **No official submission was made.**
The project remains at **KES 0** and is not ready for a certification claim.

### Initial evaluation (historical)

| Outcome                                  | Questions |
| ---------------------------------------- | --------: |
| Returned an answer                       |         7 |
| Insufficient evidence / unable to answer |        10 |
| Invalid response                         |         3 |
| **Total attempted**                      |    **20** |

The results highlight several limitations in the agent's ability to handle complex research tasks.

Although the agent returned answers for seven questions, these answers have not been verified as correct. Therefore, the figures represent operational outcomes rather than an accuracy score.

Other observations:

- The agent was able to process audio using local transcription tools.
- It could not interpret an image because image-understanding capabilities were not configured.
- Improvements to tool usage increased performance on three separate technical checks from 2/3 to 3/3.
- The project incurred no additional paid AI service costs, although existing electricity and internet costs were not measured.

No official benchmark score has been obtained.

[View detailed evaluation findings](https://github.com/Uxer-Janine/huggingface-gaia-agent/blob/codex/gaia-agent/reports/evaluation.md)

The detailed report covers all 20 attempted questions and seven targeted reruns (27 recorded attempts), with aggregate statistics, limitations, and the submission status. Private questions, attachments, answers, and traces are excluded.

![Published evaluation findings showing 7 returned answers, 10 abstentions and 3 invalid outputs](https://raw.githubusercontent.com/Uxer-Janine/huggingface-gaia-agent/2438567/docs/screenshots/evaluation-findings.jpg)

*Historical initial-evaluation screenshot, before the latest validation rerun. These counts are not an official accuracy score.*

## Conclusions and Recommendations

The project demonstrates that it is possible to build and test an AI research assistant using freely available tools.

However, the evaluation also highlights an important distinction: **producing an answer does not necessarily mean producing a correct or reliable answer.**

The agent still struggles with complex research tasks, interpreting some file types, and consistently providing sufficiently supported responses.

Future improvements should prioritize accuracy, evidence checking, and the ability to recognize uncertainty rather than simply increasing the number of questions answered.

## Next Steps

- Review the returned answers for correctness and supporting evidence
- Improve the agent's research and reasoning capabilities
- Explore additional support for images and video
- Repeat the full evaluation after improvements
- Consider an official benchmark submission once the agent produces sufficiently reliable results

---

**Project Links**

- [GitHub Repository](https://github.com/Uxer-Janine/huggingface-gaia-agent)
- [Hugging Face Project](https://huggingface.co/spaces/Makorre1/huggingface-gaia-agent)
- [Technical Documentation](https://github.com/Uxer-Janine/huggingface-gaia-agent/blob/codex/gaia-agent/docs/architecture.md)
- [Local Setup and Evaluation Instructions](https://github.com/Uxer-Janine/huggingface-gaia-agent/blob/codex/gaia-agent/docs/setup.md)
