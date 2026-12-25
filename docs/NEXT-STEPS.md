# Next steps

Already done: this repo's files (setup guide Part 2, steps 1–11). The validator was proven to fail on one bad example per rule.

The weekly check needs no setup: it runs on its own and writes to the "Upstream watch" issue. Skip the setup guide's Perplexity, Notion and label steps; they belonged to the old daily watcher.

The commands below run on your computer, in a terminal.

## A. Finish GitHub (setup guide Part 1)

1. Install the GitHub CLI and jq (macOS; on Linux use `sudo apt install gh jq`).
```bash
brew install gh jq
```
2. Log in. Choose GitHub.com → HTTPS → "Login with a web browser".
```bash
gh auth login
```
3. Let git use that login.
```bash
gh auth setup-git
```
4. Get this repo.
```bash
mkdir -p ~/code && cd ~/code && gh repo clone rust-agent-kit && cd rust-agent-kit
```
5. Open the repo settings with `gh browse --settings`, then go to **Rules → Rulesets → New ruleset → New branch ruleset**.
6. Name it `main` and set Enforcement status to **Active**.
7. Under Target branches, click **Add target → Include default branch**.
8. Tick **Restrict deletions**, **Block force pushes** and **Require a pull request before merging** (required approvals: **0**). Leave status checks unticked.
9. Click **Create**.
