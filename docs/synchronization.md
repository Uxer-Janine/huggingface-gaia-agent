# Source synchronization

GitHub is canonical: https://github.com/Uxer-Janine/huggingface-gaia-agent

The Hugging Face destination is a public Static Space. It runs no paid compute.
The source mirror and landing page do not imply certification eligibility.

Initial synchronization used the web editor to copy the reviewed public GitHub
source because the automated file chooser required a browser permission that was
not enabled. No new token or permission was created. All 42 tracked files matched
GitHub commit 63cb8f9 byte-for-byte in an independent public-content comparison.

1. Make an incremental commit with a meaningful message and run relevant tests.
2. Run `python scripts/audit-public.py` and review the diff.
3. Push the GitHub branch.
4. Run `python scripts/deploy.py` to inspect the source manifest (no upload).
5. With an existing authorized local HF login, run `python scripts/deploy.py --push`.

The script verifies that the authenticated owner matches the public Static Space,
then uploads tracked, audited source in one commit labeled with the GitHub SHA.
It never creates compute, changes hardware, configures billing, or transfers .env,
model weights, downloaded task files or private traces. Pattern scanning reduces
accidental exposure; manual diff review is still required.

For manual review/upload, `python scripts/deploy.py --archive .runtime/public-source.zip`
creates a ZIP containing only audited tracked files. Use the Space's file UI to
upload reviewed source, preserving directories. Keep credentials out of chat and Git.

Synchronization is manual and explicit; no automatic workflow requiring new write
credentials has been activated. After upload, compare the manifest's SHA256 values
with downloaded public files to verify content parity. A Hugging Face history may
have its own commit IDs while containing the same source bytes.
