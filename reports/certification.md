# Zero-cost certification investigation

No official submission has been sent. No score or certificate is claimed.

The assignment requires a Hugging Face username, a public Space code URL ending
in `/tree/main`, and task_id/submitted_answer records:
https://huggingface.co/learn/agents-course/unit4/hands-on

The existing free Static Space exposes the genuine reproducible Python source at
https://huggingface.co/spaces/Makorre1/huggingface-gaia-agent/tree/main . It hosts
the project page and source, while inference executes locally.

The published scoring API source validates agent_code as a nonempty string of
sufficient length and accepts answers as strings/numbers. Its submission handler
does not inspect the Space SDK or require hosted Gradio inference. This is a source
compatibility observation, not a claim of explicit maintainer approval for Static:
https://huggingface.co/spaces/agents-course/Unit4_scoring/blob/main/main.py

The published certificate application checks the authenticated user's recorded
official score. It does not itself inspect Space SDKs. Its code accepts a score
of at least 30, while the written instructions say above 30. Target 35% (7/20) to
avoid relying on that boundary:
https://huggingface.co/spaces/agents-course/Unit4-Final-Certificate/blob/main/app.py
https://huggingface.co/learn/agents-course/unit4/get-your-certificate

The open discussion about paid compute does not contain a maintainer-approved
free-hosting alternative at inspection:
https://huggingface.co/spaces/agents-course/Unit4-Final-Certificate/discussions/208

Conclusion: the genuine Static Space code URL is consistent with the documented
public-source URL format and can be presented as a proposed submission link.
Actual acceptance, score recording and eligibility can only be verified after
the user approves the exact submission and the official service processes it.
Do not claim that backend permissiveness alone guarantees certification.

No paid hosting, credits, subscriptions, account upgrades or alternate scoring
services are needed for local evaluation. If the official workflow rejects this
free code-hosting approach or explicitly requires paid hosting, stop and report
that blocker. Do not purchase anything or invent an accepted alternative.

After an approved, recorded qualifying submission: verify the leaderboard entry,
then have the user sign into the official certificate portal with Makorre1 and
confirm the exact name to print. Only record success after official issuance:
https://huggingface.co/spaces/agents-course/Students_leaderboard
https://huggingface.co/spaces/agents-course/Unit4-Final-Certificate
