# Next steps

Already done: this repo's files (setup guide Part 2, steps 1–11). The validator was proven to fail on one bad example per rule.

The commands below run on your computer, in a terminal.

## A. Finish GitHub and the secrets (setup guide Part 1)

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
5. Create the three labels.
```bash
gh label create needs-review --color FBCA04 --description "Automation PR waiting for review" && gh label create research --color 1D76DB --description "Ask Perplexity to draft a kit change" && gh label create crate-bump --color 0E8A16 --description "Dependabot: breaking crate release"
```
6. Open the repo settings.
```bash
gh browse --settings
```
7. Go to **Actions → General**. Under Workflow permissions, tick **Allow GitHub Actions to create and approve pull requests**, then click **Save**.
8. Go to **Rules → Rulesets → New ruleset → New branch ruleset**.
9. Name it `main` and set Enforcement status to **Active**.
10. Under Target branches, click **Add target → Include default branch**.
11. Tick **Restrict deletions**, **Block force pushes** and **Require a pull request before merging** (required approvals: **0**). Leave status checks unticked.
12. Click **Create**.
13. In Perplexity, open **Settings → API**, add a payment method or credit, and generate an API key.
14. Save the key (paste it when asked).
```bash
gh secret set PERPLEXITY_API_KEY
```
15. Open Notion's integrations page and create an internal integration called `rust-agent-kit`. Copy its secret.
```text
https://www.notion.so/my-integrations
```
16. Open the original **Task Database** as a full page (not the view on your Tasks page). Use **••• → Connections** to add `rust-agent-kit`.
17. Save the Notion secret.
```bash
gh secret set NOTION_TOKEN
```
18. Save the Task Database ID: the 32-character part of that page's URL, before `?v=`.
```bash
gh secret set NOTION_TASKS_DB_ID
```
19. Your title column is called `Task`, so set it.
```bash
gh variable set NOTION_TITLE_PROP --body "Task"
```

## B. Start the watcher

20. Run the update workflow once. On this first run it only records where each source stands. It doesn't call Perplexity.
```bash
gh workflow run update.yml
```
21. Watch it finish.
```bash
gh run watch
```
22. Merge the "kit: seed watcher state" PR it opened.
```bash
gh pr list --label needs-review --web
```
23. Test the Perplexity path.
```bash
gh issue create --title "skills/crate-notes/references/tokio.md: current tokio 1.x guidance for small services" --body "Primary source: https://github.com/tokio-rs/tokio/blob/master/tokio/CHANGELOG.md" --label research
```
24. Watch the run. If it stops with "Perplexity reply had no text", follow step 16 of Part 2 in the setup guide.
```bash
gh run watch
```
25. Review the PR and check that a Notion task appeared. Merge it if every line checks out against its link; otherwise close it.
26. In Perplexity, create one weekly Task (or a weekly Automation, if that's what your app shows) using the prompt in setup guide Part 2, step 19.

## C. Build the homelab project space

27. Follow setup guide **Part 3**. Two parts of the guide are already done: step 5 (creating the kit) and Part 2 (filling it). Create the private repo now if you haven't yet.
```bash
cd ~/code && gh repo create homelab --private --add-readme --clone
```
