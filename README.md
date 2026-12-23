# rust-agent-kit

Author: Fara

Skills, subagents and reference notes for my Rust coding agent in Claude Code and Grok Build (formerly Cursor).
My `homelab` repo copies `skills/` and `agents/` into its `.claude/` folder with `scripts/sync-kit.sh`.
This repo is public, so nothing private goes in: `scripts/validate.py` fails on private IPs, keys and tokens.
Every Monday `watch/watch.py` checks Rust, pstack, BeautifulRust and my tracked crates, and comments on the "Upstream watch" issue only when one changed. It needs no API key.
`.github/workflows/secrets.yml` is a shared secret scan my other repos call.
`skills/rust-best-practices` and `skills/rust-review` are vendored from [BeautifulRust](https://github.com/morganlinton/BeautifulRust) under the MIT license.

Setup: [docs/NEXT-STEPS.md](docs/NEXT-STEPS.md) (what's left) and [docs/setup-guide.md](docs/setup-guide.md) (full research report).

Ideas to try later: [ideas/](ideas/), one file each, written so a Claude Code session can pick it up and test it. Audits: each idea file says how to check it and when to delete it.

License: [MIT](LICENSE). Third-party skills under `skills/` keep their own licenses (see the LICENSE files inside them).
