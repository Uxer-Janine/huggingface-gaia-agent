# Requirements and infrastructure verification

Official assignment: https://huggingface.co/learn/agents-course/unit4/hands-on

- Twenty selected Level 1 GAIA validation questions.
- Exact-match answers without FINAL ANSWER prefix.
- Username, public Space /tree/main code URL, and task_id/submitted_answer pairs.
- API description calls agent_code Python class code, while the template and course
  explicitly send a Space URL. Follow the template/course for this discrepancy.
- POST /submit updates the leaderboard; no separate private score-only endpoint is
  documented. Therefore no official score can be obtained before submission approval.
- Certificate instructions say above 30%; target >=35% (7/20) avoids the boundary.

Certificate: https://huggingface.co/learn/agents-course/unit4/get-your-certificate
Portal: https://huggingface.co/spaces/agents-course/Unit4-Final-Certificate
Leaderboard: https://huggingface.co/spaces/agents-course/Students_leaderboard
API: https://agents-course-unit4-scoring.hf.space/docs
Template: https://huggingface.co/spaces/agents-course/Final_Assignment_Template/tree/main

Authenticated accounts observed: Hugging Face Makorre1 (browser profile settings);
GitHub Uxer-Janine (connected GitHub user API). No HF CLI token is cached.
No model provider API credentials were present among the checked standard variables.

Hardware: Ryzen 7 PRO 4750U, 16 logical processors, 16,539,521,024 bytes RAM,
integrated Radeon graphics, approximately 214 GB free disk at inspection.
Selected initial local model: Qwen3 4B Q4_K_M on CPU, no paid inference.

The signed-in new-space page explicitly disables Gradio/Docker for this account
and says they require a paid plan; Static is free. Official documentation agrees:
https://huggingface.co/docs/hub/en/spaces-overview

An unresolved course discussion raises the same free-hosting problem:
https://huggingface.co/spaces/agents-course/Unit4-Final-Certificate/discussions/208
No maintainer-approved static/local alternative was found there. Do not claim one.

Additional references inspected: unit4/introduction, unit4/what-is-gaia, the official
agents-course GitHub repository, https://huggingface.co/papers/2311.12983,
https://huggingface.co/spaces/gaia-benchmark/leaderboard,
https://huggingface.co/blog/open-deep-research,
https://huggingface.co/docs/smolagents/en/index and its GitHub repository.
A direct small tool loop was selected to keep local CPU overhead and dependencies
under control; framework choice is not mandated by the official assignment.

No hidden ground-truth labels or solution repositories were retrieved. Only the
official question endpoint was used to inspect task requirements.

All five listed task attachments return HTTP 404 from the official file endpoint.
The live attachment integration test therefore fails upstream; it is kept as a
real failing opt-in check, not marked passed. The official repository tracks this:
https://github.com/huggingface/agents-course/issues/647
Search, public retrieval, question retrieval, and schema checks passed live.
