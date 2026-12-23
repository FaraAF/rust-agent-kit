> **2026-12-21:** the Perplexity and Notion watcher in Part 2 was replaced by a weekly check with no API key (`watch/watch.py`). Skip its secrets, labels and steps. The rest still applies.

# Build a self-checking Rust agent workspace

**Cursor is now Grok Build.** SpaceX completed its purchase of Cursor in August 2026 and renamed the desktop app around 30 November. The Grok Build docs still use `.cursor/` paths, and the app reads Claude Code's `.claude/skills/` and `.claude/agents/` folders, so one repo can still serve both tools. You asked how someone who has never written Rust should set up an AI "Rust developer" that works in Claude Code and Grok Build, built on Lauren Tan's pstack principles. You also asked how to keep its skills and references current cheaply with Perplexity, and where that repo should live.

The answer is **two GitHub repos, with the compiler rather than prose carrying the rules**:

- **A private `homelab` Cargo workspace.** It holds a short AGENTS.md whose core is a rule-to-enforcer table, with no CLAUDE.md. BeautifulRust's skills and a crate-notes skill are copied into `.claude/skills/`. Workspace lints and a `clippy.toml` produce error messages that name the fix. A Stop hook and CI both run the same `scripts/verify.sh`.
- **A public `rust-agent-kit` repo.** It holds the skills and references. Perplexity's Sonar API runs only when something has actually changed. There are three triggers: a free daily GitHub Actions check (no LLM), a merged Dependabot bump, or an issue you label `research`. Each run costs about a cent, roughly $0.20–$1.20 a month. Every change arrives as a pull request plus a Notion task for you to merge or reject. The maintenance loop uses no Claude at all.

pstack (v0.15.51, unchanged since your snapshot) is the on-demand method in both tools. Turn obra/superpowers off for this project, because its always-on bootstrap would duplicate every clarify, plan and review step.

GitHub beats GitLab, Codeberg, Notion and Obsidian for three reasons: both agents install from Git, Claude Code's `owner/repo` shorthand means GitHub, and on the Free plan only public repos get free Actions and branch rulesets.

Three Perplexity facts are still unresolved:

- whether Tasks still exist alongside Automations
- how large Pro's weekly Computer allowance is
- whether Pro still includes $5 a month of API credit

None of them changes the design, which needs only the pay-as-you-go API.

The report ends with ready-to-paste setup steps, in the order you run them.

## Grok Build still reads `.claude/`, so one layout serves both tools

SpaceX completed its Cursor purchase in August 2026 and announced that Cursor "will become the Grok Build desktop app", and Cursor's model docs were archived on 29 November ([The New Stack](https://thenewstack.io/spacex-cursor-grok-build/)). The owner says **"the core app experience is unchanged"**. `@Cursor` mentions became `@Build` from 7 December, and OpenAI models are being withdrawn ([The Next Web](https://thenextweb.com/news/grok-build-cursor-rename-spacexsi-agents-window)). cursor.com/docs pages now redirect to docs.grok.com, which still documents `.cursor/` folders and `/add-plugin` ([Grok Build skills docs](https://docs.grok.com/build/agents-window/skills)). There is a separate Grok Build terminal app that claims zero-config Claude Code compatibility ([Grok Build TUI docs](https://docs.grok.com/build/features/skills-plugins-marketplaces.md)). In this report, "Grok Build" means the desktop Agents Window, the app you knew as Cursor.

**AGENTS.md is the one instruction file both tools read.** Claude Code reads it natively from **v2.1.277**, but only when no CLAUDE.md or CLAUDE.local.md exists. Adding either one switches AGENTS.md off under the default setting, and the docs advise staying under 200 lines ([Claude Code memory docs](https://code.claude.com/docs/en/memory)). Grok Build reads AGENTS.md at the root and in subfolders ([Grok Build rules docs](https://docs.grok.com/build/agents-window/rules)). The two tools' rule folders do not cross over: the Agents Window ignores `.claude/rules/`, and Claude Code ignores `.cursor/rules/*.mdc`. The setup therefore forbids CLAUDE.md and uses no rules folders at all.

Skills and subagents can share a single committed copy. The Agents Window loads `.claude/skills/` "for compatibility" and requires each skill's `name` to match its folder name ([Grok Build skills docs](https://docs.grok.com/build/agents-window/skills)). It also reads `.claude/agents/` ([Grok Build subagents docs](https://docs.grok.com/build/agents-window/subagents)). Claude Code does not read `.agents/skills/` ([BeautifulRust README](https://github.com/morganlinton/BeautifulRust)), so `.claude/` is the only verified shared path.

Outside Claude Code, only a few frontmatter fields are portable: `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools` ([Claude Code skills docs](https://code.claude.com/docs/en/skills)). Grok Build's subagent table lists no `tools` field. The reviewer subagent below therefore keeps Claude-only extras to two lines, which Grok Build will most likely ignore (not verified). One open question remains: the Grok Build docs mention an "Include Third-Party Plugins, Skills, and Other Configs" toggle, and it is unconfirmed whether that toggle gates `.claude/` loading. The setup steps check it.

**Hooks are the one piece that needs testing in Grok Build.** In Claude Code, exit code 2 behaves differently by event: on PostToolUse it "shows stderr to Claude", and on Stop it "prevents Claude from stopping". Stop hooks are capped at 8 consecutive continuations ([Claude Code hooks](https://code.claude.com/docs/en/hooks)). Lydia Hallie's Summit talk made the same point: a hook that exits 1 still lets the task complete ([Developers Digest write-up](https://www.developersdigest.tech/blog/lydia-hallie-rethinking-claude-code-best-practices-ai-engineer-2026)).

Grok Build uses `.cursor/hooks.json`, where a `stop` hook can return a `followup_message`, with a `loop_limit` that defaults to 5. It "can load hooks from third-party tools like Claude Code", matches exit-2 behaviour and aliases `CLAUDE_PROJECT_DIR`. However, `loop_limit` defaults to null (no cap) for Claude Code hooks ([Grok Build hooks](https://docs.grok.com/build/agents-window/hooks)).

The design follows from that:

- Both tools call the same scripts.
- The scripts cap their own retries at 3.
- `.claude/settings.json` comes first. Add `.cursor/hooks.json` only if a test shows Grok Build does not run the Claude hooks; otherwise every hook would run twice.
- Formatting runs after each edit. Clippy and tests run once, at Stop. Running them after every edit feeds the agent half-finished states and wastes context.

Keep MCP minimal. Claude Code's official **rust-analyzer-lsp** plugin gives diagnostics and navigation natively ([claude.com/plugins](https://claude.com/plugins/rust-analyzer-lsp)). The docs.rs MCP servers are stale or experimental (for example [nuskey8/docs-rs-mcp](https://github.com/nuskey8/docs-rs-mcp), last pushed July 2025). For small crates, cargo's own diagnostics already give the agent what it needs.

## Tan's trust pyramid maps onto Rust's compiler, lints and one verify script

Lauren Tan gave the talk "All Code Is Slop (Except Mine)" on 11 November 2026. It argues that when an agent repeats a mistake, the fix belongs in the codebase, an API or an executable check, not another warning in AGENTS.md ([talk page](https://ai.engineer/code/2026/talks/lauren-tan)). Her **trust pyramid** ranks enforcement layers. Codebase design and static analysis are the widest and most trusted. Formal and runtime verification sit in the middle. Prose is the narrowest layer, reserved for real judgment calls.

Her team's numbers show the method at scale ([talk summary](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine)):

- Lint rules grew from **7 in July to 167 by 1 November**.
- Comment count fell from **65,824 to 1,227**.
- A single zero-delay timer workaround spread to **183 copies** in five weeks, because agents copy the nearest example.

The rule that ties it together is "Don't automate a bad loop."

pstack's `/correct` skill turns this into a procedure ([correct SKILL.md](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md)):

- **Fix order:** architecture first, then types, then "a lint or CI check whose error names the file, type, or function to use instead", then tests, with docs last.
- **When to act:** "A class counts once it has happened twice."
- **Proof:** "Prove each new check fails on a real past mistake." The same command runs locally and in CI.
- **Exceptions:** each carries a reason, an expiry date and a human's approval.
- **Bookkeeping:** the agent instruction file keeps a table pairing each rule with its enforcer.

`/no-prose` later prunes that file by blinded ablation ([no-prose SKILL.md](https://github.com/cursor/plugins/blob/main/pstack/skills/no-prose/SKILL.md)). **That rule-to-enforcer table is the backbone of the AGENTS.md below.** Every row names a check, and any row without one is a candidate for `/correct`.

Rust supplies a tool for each layer:

- **Architecture: the crate graph.** One virtual workspace holds shared libraries in `crates/` and one binary per tool in `tools/`. It uses `resolver = "3"`, edition 2024, and lints centralised in `[workspace.lints]`. There is a trap: each member must opt in with `[lints] workspace = true`, or the lints silently don't apply ([Cargo Book: workspaces](https://doc.rust-lang.org/cargo/reference/workspaces.html); [Schwartz](https://emschwartz.me/your-clippy-config-should-be-stricter/)). `verify.sh` checks this.
- **Types.** Use newtypes and enums instead of raw primitives and strings, `thiserror` in libraries and `anyhow` in binaries ([Microsoft Rust guidelines for AI](https://microsoft.github.io/rust-guidelines/guidelines/ai/index.html); [Ardan Labs](https://www.ardanlabs.com/news/2026/writing-better-rust-with-ai-coding-agents-what-the-compiler-cant-catch/)).
- **Lint.** The lints that catch agent habits are mostly in Clippy's **restriction group, which is off by default**: `unwrap_used`, `expect_used`, `todo`, `allow_attributes_without_reason` and others. You must opt in to them ([Schwartz](https://emschwartz.me/your-clippy-config-should-be-stricter/)). `clippy.toml`'s `disallowed-methods` entries take `reason` and `replacement` fields, so the error message names the fix ([Clippy configuration](https://doc.rust-lang.org/clippy/lint_configuration.html)). That is Tan's "lint whose error names the fix", built into Rust.
- **Tests.** cargo-nextest at **0.9.150 or later**, because 0.9.125–0.9.149 are affected by GHSA-vc25-qg58-w57c. Doctests run separately, since nextest skips them ([nexte.st](https://nexte.st/)).

Pin the toolchain to the exact current release: **Rust 1.100.1 (27 November 2026), edition 2024** ([Rust blog releases](https://blog.rust-lang.org/releases)). Use an exact version, not `stable`, because new Clippy lints in a newer toolchain can break code that hasn't changed ([Schwartz](https://emschwartz.me/your-clippy-config-should-be-stricter/)). Rust 1.100 also added a built-in `unused_dependencies` lint and a `global-min-publish-age` setting, which holds back crate versions published too recently ([Rust 1.100.0 announcement](https://blog.rust-lang.org/2026/11/12/Rust-1.100.0/)). With cargo-deny in CI, the supply-chain checks are covered from day one.

Crate churn is what most often catches agents out:

- **axum 0.8:** the old `/:id` route syntax compiles but **panics at startup** ([axum CHANGELOG](https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md)).
- **rand:** renamed its core API twice, ending with `Rng` becoming `RngExt` in 0.10 ([rand CHANGELOG](https://github.com/rust-random/rand/blob/master/CHANGELOG.md)).
- **reqwest 0.13:** made `query` and `form` opt-in features ([reqwest CHANGELOG](https://github.com/seanmonstar/reqwest/blob/master/CHANGELOG.md)).
- **sqlx 0.9:** query functions now take `impl SqlSafeStr` ([sqlx CHANGELOG](https://github.com/launchbadge/sqlx/blob/main/CHANGELOG.md)).

The compiler rejects most of these. The axum panic slips past it, so it needs a startup smoke test. That makes the kit's crate-notes skill a speed aid; the compiler and the smoke test are the real enforcers.

Formal verification can wait. **pstack's `statechart` skill has a Lean 4 proof mode that requires Lean exactly v4.34.1.** Its TLA+ mode installs TLC and Java via `mise` on the first run. It needs Node 22.18–22.x or ≥23.6, Bun ≥1.1.5, or Deno ≥2.0 ([statechart SKILL.md](https://github.com/cursor/plugins/blob/main/pstack/skills/statechart/SKILL.md)). Lean support landed on 28 November ([pstack commits](https://github.com/cursor/plugins/commits/main/pstack)), which explains why one web skill page described TLA+ only. The repo is the authority. Reach for `statechart` when a tool gets a lifecycle or retries, such as a backup job. Use Kani for small pure functions ([Kani README](https://raw.githubusercontent.com/model-checking/kani/main/README.md)), and skip Verus and Creusot, which need proofs written throughout the code.

## pstack drives, BeautifulRust supplies the Rust, superpowers sits out

**pstack is still v0.15.51.** Your snapshot commit `86f7cde` is identical to HEAD `c6a1d764` for every pstack path ([pstack plugin.json](https://github.com/cursor/plugins/blob/main/pstack/plugin.json)). Its contents ([pstack README](https://github.com/cursor/plugins/tree/main/pstack)):

- **60 skill folders: 36 workflow skills and 24 one-principle skills.** All but `setup-pstack` are manual-only.
- `/poteto-mode`, the entry point, routes each task to one of **22 playbooks**.
- No Rust skill.
- In Claude Code it installs from the `cursor/plugins` marketplace. Commands carry a prefix (`/pstack:poteto-mode`), and auto-update is off for third-party marketplaces.
- Code delegates default to "opus 5.5 at xhigh". `/setup-pstack` changes this, which matters because "pstack can spin up several agents for a single task" ([flaviocopes](https://flaviocopes.com/pstack)).

**Run pstack, not obra/superpowers, in this project, and never both.** Superpowers (MIT, **336,799 stars**) is excellent, but it is built to be always on. A SessionStart hook injects its bootstrap in Claude Code and Cursor. It declares "Mandatory workflows, not suggestions". Its pipeline runs brainstorm, plan, worktree, subagent development, TDD ("deletes code written before tests") and review ([obra/superpowers](https://github.com/obra/superpowers)). pstack's manifest has no hooks and runs only when called ([pstack plugin.json](https://github.com/cursor/plugins/blob/main/pstack/.cursor-plugin/plugin.json)). The two cover the same stages, so running both gives you two clarification rounds, two plans and two reviews per task.

pstack wins here because it encodes exactly the principles you asked for:

- `/correct` builds the rule-to-enforcer table.
- `/reflect` keeps only lessons that "will still hold in six months".
- `/no-prose` shrinks AGENTS.md.
- The verification-skill generator is, in pstack's own words, the part that "pays off the most" ([guide 01](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/01-setup.md)).

The case for superpowers is real. An always-on method is kinder to a beginner who forgets to type commands, and mandatory TDD is good discipline for a learner. If you find you rarely invoke pstack, switch completely rather than running both. In Grok Build, keep `/poteto-mode` active with a Custom Mode (Option+Enter on Mac, Alt+Enter on Windows) ([pstack README](https://github.com/cursor/plugins/tree/main/pstack)).

One disagreement needs a beginner-specific answer. Tan writes "i don't believe in planning. the best spec is code" ([pstack README](https://github.com/cursor/plugins/tree/main/pstack)). Anthropic, by contrast, recommends explore, then plan, then code ([Claude Code best practices](https://www.anthropic.com/engineering/claude-code-best-practices)). Her argument assumes a reviewer who reads code fluently. **For someone who can't yet read Rust well, an English plan is the one artifact you can genuinely review.** Use plan mode for any change that touches several files; pstack's own multi-phase-plan playbook does the same job.

**BeautifulRust provides the Rust knowledge.** It is MIT-licensed, has **2,301 stars** and was pushed on 11 December. It contains `rust-best-practices` (loads whenever Rust is written), `rust-review` and `rust-port`, distilled from the Google style guide, the Rust API Guidelines, Effective Rust and Microsoft's guidelines. In its own benchmark, Claude Code went from **72/85 to 80/85** with the skills. That was a single run graded by a Claude model, and the skills hurt one Bevy task ([BeautifulRust](https://github.com/morganlinton/BeautifulRust)). It is not a Grok Build marketplace plugin, so the kit vendors it into `.claude/skills/`.

Some alternatives to skip:

- **leonardomso/rust-skills** (268 rules) overlaps heavily ([repo](https://github.com/leonardomso/rust-skills)). Don't auto-load both.
- **Microsoft's guidelines as one agent file** cost about **34k tokens** ([Microsoft agents page](https://microsoft.github.io/rust-guidelines/agents/index.html)). Never load them on every session.
- **Generic Rust subagents** are dated, for example `rust-pro`'s "Rust 1.75+" ([wshobson/agents](https://github.com/wshobson/agents/blob/main/plugins/systems-programming/agents/rust-pro.md)). The kit ships a thin `rust-reviewer` that preloads `rust-review` instead.

**Learning has to be designed in.** Anthropic ran a randomized trial with 52 mostly junior engineers learning a new Python library. Those who fully delegated to AI scored **50% vs 67%** on a comprehension quiz. The biggest gap was on debugging questions, and there was no significant time saving ([Anthropic research](https://www.anthropic.com/research/AI-assistance-coding-skills)). Learners who asked for explanations or fixed their own errors kept their scores at 65% or above. That is why the AGENTS.md below has the agent explain each new concept in its reply and propose test cases for you to edit before it implements. It is also why pstack's `/teach`, `/how` and `/bro` matter more to you than `/arena` or `/swarm`.

Do Rustlings 6.5.0 alongside the Rust Book ([Rustlings](https://github.com/rust-lang/rustlings)). For deployment to a Pi, cargo-zigbuild 0.24.1 plus `scp` plus a systemd unit is the simplest path ([cargo-zigbuild](https://crates.io/crates/cargo-zigbuild)). By contrast, `cross`'s last crates.io release was February 2023 ([crates.io](https://crates.io/crates/cross)).

## A one-cent Perplexity call fires only after a free check sees change

None of the upstream sources can push events to you, because creating a webhook needs admin rights on the source repo ([GitHub Docs](https://docs.github.com/en/webhooks/using-webhooks/creating-webhooks)). The design therefore splits work by cost. A script compares the newest Rust release post, the newest pstack commit and the newest BeautifulRust commit against stored values, once a day, on GitHub Actions. That is **free in public repos** ([Actions billing](https://docs.github.com/en/billing/managing-billing-for-github-actions/about-billing-for-github-actions)). Perplexity runs only when the comparison differs.

Where you own the source, real events replace even that check:

- Dependabot watches a `tracked-crates/Cargo.toml` (it supports cargo, per its [supported ecosystems](https://docs.github.com/en/code-security/dependabot/ecosystems-supported-by-dependabot/supported-ecosystems-and-repositories)). Merging a Dependabot bump to main starts a run.
- Labelling an issue `research` starts a run.

This is consistent with pstack's own practice. Its `watch-pr` script polls with capped sleeps, and `/loop` re-checks "on events or a heartbeat" ([guide 07](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/07-overnight.md)). Tan's actual rule is to "extract out the deterministic parts" into scripts ([SozAI transcript](https://sozai.app/transcript/lauren-tan-30-ai-agents-ship-prs/)), not to refuse every check.

| Design | Monthly cost | Who decides "something changed" | Review | Fit with Tan |
|---|---|---|---|---|
| (a) Perplexity Task emails a digest; you edit by hand | $0 extra on Pro | The LLM, every run | Implicit | Poor: LLM polling plus manual work |
| (b) Perplexity Computer Automation edits the repo | Credits per run; Pro allowance unpublished | The agent | Configurable approvals | Mixed: real events, but judgment does the gating |
| (c) Actions script → Perplexity API → PR | ≈ $0.20–$1.20 | A script | PR | Strong |
| **(d) Dependabot for crates + (c)** | Same as (c); bumps cost $0 | Dependabot plus a script | PR | **Recommended** |
| (e) Claude Code GitHub Action | Anthropic API billing | Claude | PR | Works, but spends what you're saving for coding |

The cost figure comes from published prices. `perplexity/sonar` costs **$0.25 input / $2.50 output per million tokens** ([Agent API models](https://docs.perplexity.ai/docs/agent-api/models)), and each web search adds $0.0025 ([pricing](https://docs.perplexity.ai/getting-started/pricing)). A typical update call is about 8k tokens in and 1.5k out, so it costs **about a cent**. At 20–40 real changes a month that comes to $0.20–$1.20.

Three alternatives lose for now:

- **Perplexity's Monitor API** (launched 16 November) pushes page diffs to signed webhooks for $1 per 1,000 runs ([Monitor API](https://www.perplexity.ai/hub/blog/introducing-perplexitys-monitor-api)). It needs a webhook receiver, and it puts an LLM judge (Decider) inside the gate.
- **Computer Automations** do trigger on GitHub events and cost nothing while waiting ([Automations post](https://www.perplexity.ai/hub/blog/computer-adds-automations-for-ongoing-work)). But which GitHub events they accept is undocumented, and run cost depends on an allowance Perplexity doesn't publish.
- **The Claude Code Action** bills the Anthropic API ([claude-code-action](https://github.com/anthropics/claude-code-action)).

The one deliberate exception is a weekly Perplexity Task that scans for fuzzy "new best practice" news, because no feed exists for that. Tasks cost nothing extra on Pro, are capped at ten per account and have no hourly option ([Tasks help](https://intercom.help/perplexity-ai/en/articles/11521526-perplexity-tasks)). You turn any item that matters into a `research` issue, so a human still decides what reaches the repo.

**Three Perplexity facts conflict between sources and stay unresolved:**

- **Tasks vs Automations.** The 29 September post says Automations "replace Scheduled Tasks", yet the undated Tasks help article still describes Tasks. Check which one your app shows.
- **Pro's Computer allowance.** Since 25 November it is a weekly meter of unpublished size, which "resets seven days later" ([Perplexity blog](https://perplexity.ai/hub/blog/perplexity-pro-now-includes-weekly-computer-usage)). There is also a one-time 4,000-credit bonus, while Max gets 10,000 credits a month ([Help Center](https://intercom.help/perplexity-ai/en/articles/13837784-what-is-computer)).
- **The $5 Pro API credit.** The Help Center still promises "$5 in monthly credits" ([API billing](https://intercom.help/perplexity-ai/en/articles/10354847-api-payment-and-billing)). A 28 March report says the credit was removed on 12 February ([Goosed.ie](https://goosed.ie/news/perplexity-pro-quietly-removes-free-api-credits)).

The recommended design needs only the pay-as-you-go API, so none of these change it. Check Settings → API to see whether the $5 appears.

**Safety comes from structure, not from trusting the model:**

- Perplexity's output lands on a branch, never on `main`.
- A deterministic validator runs before any PR opens. Every stage can stop the line, which is pstack's own rule for event-driven loops ([guide 07](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/07-overnight.md)).
- Each source keeps its state in its own file, and branch names are derived from the upstream value, so re-runs never duplicate a PR.
- On GitHub only people with triage or write access can add labels, so strangers who open issues on your public kit can't spend your Perplexity credit.

## A public GitHub kit beats every free alternative

| Option | Can the agents install from it? | Review / diffs | Free-tier catch | Verdict |
|---|---|---|---|---|
| GitHub, public | Yes: Claude `owner/repo` shorthand; Grok "From GitHub Repository" | PRs plus free rulesets | Scheduled workflows pause after 60 idle days | **Use for the kit** |
| GitHub, private | Yes, with `gh auth setup-git` | PRs, but no rulesets on Free | $12/month Actions allowance | **Use for homelab code** |
| GitLab | Claude via full URL only; Grok only on paid team marketplaces | Merge requests | 400 CI minutes, card on file | No |
| Codeberg | Git, but private space is for FOSS contributors only (100 MB) | PRs | CI by request | No |
| Notion | No | No diffs | GitHub sync is Business-plan only | Task queue only |
| Obsidian | No, it edits local files | Via Git | Sync ($4–5/month) adds nothing the agents read | Optional editor |
| Google Drive / Hugging Face | Not researched; no plugin install path found | — | — | No |

Sources for the table:

- **GitHub:** Claude Code's `owner/repo` shorthand always means github.com, and other hosts need a full URL ([Claude Code: host a marketplace](https://code.claude.com/docs/en/plugins/host-marketplace.md)). Grok Build supports GitLab, Bitbucket and Azure DevOps only for team marketplaces, which need the Teams or Enterprise plan ([Grok Build plugins](https://docs.grok.com/build/agents-window/plugins)).
- **GitLab Free:** 400 compute minutes, and shared runners need a card on file ([GitLab pricing](https://about.gitlab.com/pricing/)).
- **Codeberg:** tolerates up to 100 MB of private content, and only for people who contribute to free software ([Codeberg FAQ](https://docs.codeberg.org/getting-started/faq/)).
- **Notion:** its official GitHub sync is one-way and needs the **Business plan** ([Notion Help](https://www.notion.com/help/github)).
- **Obsidian:** the app is free, and Sync costs $4–5 a month ([Obsidian pricing](https://obsidian.md/pricing)).

Notion's real job is the review queue: the automation drops a task into your Tasks database for each PR. You can also open the kit folder as an Obsidian vault for comfortable editing, with Git doing the syncing.

**Public versus private is the deciding setting.** On GitHub Free, rulesets work only in public repos; private repos need Pro, Team or Enterprise ([About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets); [GitHub plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)). Actions are free on public repos. Private repos get **$12 a month of compute**, which is far more than the homelab CI needs ([Actions billing](https://docs.github.com/en/billing/managing-billing-for-github-actions/about-billing-for-github-actions)).

The kit contains nothing private, so it goes public with a ruleset that requires a PR to change `main`. Its validator fails the build if a private IP address or a key ever appears. The homelab code will contain hostnames, so it stays private. On Free that means no ruleset, so the gates there are a Claude Code permission that blocks `git push`, plus CI. You push.

One public-repo catch: scheduled workflows are switched off after **60 days without repository activity** ([GitHub events docs](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)). Merged update PRs keep the repo active. If GitHub emails you that the workflow was disabled, re-enable it in the Actions tab.

The homelab repo takes skills from the kit by **plain copy**, not as a plugin. `scripts/sync-kit.sh` copies the kit's `skills/` and `agents/` into `.claude/` and writes `.claude/kit.lock`, which records the kit commit and a hash of the copied files. `verify.sh` fails if those files are edited in place, so `/reflect` or an agent can't silently fork a kit skill; the failure message says to change the kit instead.

A plugin marketplace would be tidier, and Claude Code's format is documented ([Create a marketplace](https://code.claude.com/docs/en/plugin-marketplaces)). Two things argue against it for now. Grok Build requires a `.cursor-plugin/marketplace.json` whose exact shape this research could not verify. And `.claude/skills/` is the only path confirmed to work in both tools. When a second project appears, you can add both manifests. `cursor/plugins` itself carries `.claude-plugin` and `.cursor-plugin` at its root ([cursor/plugins](https://github.com/cursor/plugins)), so one repo can serve both tools that way.

The automation needs no personal token. It uses the workflow's built-in token, scoped to the permissions each job declares. GitHub recommends GitHub Apps over personal tokens for long-lived automation ([GitHub Docs](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/deciding-when-to-build-a-github-app)), and the built-in token sidesteps that choice entirely.

There is one design consequence, from general GitHub behaviour this research did not re-verify: PRs opened with the built-in token don't start other workflows. The update job therefore runs the validator itself before it opens a PR, and the ruleset should not require status checks, or bot PRs could never be merged.

## Where the sources disagree, and what this report does

| Topic | Conflict | Resolution |
|---|---|---|
| statechart and Lean | A web skill page shows TLA+ only; the pstack repo shows a Lean 4 mode, added 2026-11-28 | **The repo wins:** Lean must be exactly v4.34.1 |
| Clippy after every edit vs at Stop | One set of notes runs clippy on every edit with exit 2 | Format per edit; clippy and tests at Stop, so the agent isn't fed half-finished states |
| `deny` vs `warn` lint levels | Two draft configs differ | `warn` everywhere, turned into errors by `-D warnings` in hooks and CI (one policy) |
| `expect_used` | Schwartz lists it as optional | On: agents use `.expect()` as an `unwrap()` with a comment |
| Perplexity Tasks vs Automations | "Replace Scheduled Tasks" post vs a live help article | **Unresolved**; check the app |
| Pro Computer allowance | Weekly meter of unpublished size; one-time 4,000-credit bonus | **Unresolved**; not needed by this design |
| Pro $5/month API credit | Help Center says yes; press says removed 12 Feb 2026 | **Unresolved**; check Settings → API |
| Grok Build running `.claude/` hooks, and the third-party toggle | Documented, but not tested | A test step in Part 3 |
| Perplexity Agent API response fields | Not on the pages read | The sketch fails loudly with the reply's keys on the first run |
| Notion API version header | Not re-verified | Marked in the script |
| `rustup toolchain install` with no arguments | Not verified on current rustup | Kept in CI with a fallback noted |
| Dependabot on a Cargo.toml with no lockfile | Not verified | Check the first week's PRs |

## Corrections to your earlier digest

| Digest item | What the sources show |
|---|---|
| Speaker attribution at ~54:16 | On the Day 1 livestream this falls inside **Michelle Chen's (Cloudflare)** talk, which starts at 0:40:09. Tan's slot is **1:01:02–1:18:38** ([schedule](https://ai.engineer/code/2026); [talk page](https://ai.engineer/code/2026/talks/lauren-tan)). If the "simplify" point is from Day 1, Philipp Schmid's "I deleted 90% of my harness" (2:21:16) is the likeliest source. That is a lead, not a confirmation. |
| Webhook tip at ~1:19:44 | This falls about a minute after Tan's session ends, in an unlisted gap before the next item at 1:30:40. It may be MC or Q&A material. Don't credit it to Tan without rewatching. |
| "Lucas Mayor" | Not on the Day 1 schedule. The closest names are **Luke Alvoeiro** (Factory, "Earning Autonomy", 3:42:45) and **Lucas Meijer** (a 10 November workshop). Your timestamps may come from a different video. |
| Tan says to prefer webhooks over polling | Only partly. She describes event-started loops: a Linear ticket, Slack message or alert starts Grok Bot ([talk summary](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine)). **But pstack's own `watch-pr` script polls with capped sleeps** (commit `fe096ef`, 23 October), and `/loop` re-checks on "events or a heartbeat" ([guide 07](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/07-overnight.md); [commits](https://github.com/cursor/plugins/commits/main/pstack)). |
| "Trust before parallelism" quoted as Tan's | That phrase comes from secondary write-ups. Her words are "fearless parallelism", and the guide says to earn trust through four conditions before letting a loop run ([pstack README](https://github.com/cursor/plugins/tree/main/pstack)). |
| Tan's employer | The ai.engineer speaker page lists her as Principal Engineer at **SpaceXSI**, working on Grok Bot. The pstack README still says Cursor ([speaker page](https://ai.engineer/speakers/lauren-tan)). |
| ~8,000 Perplexity credits | Matches no published figure. Pro has a weekly meter plus a one-time 4,000-credit bonus; Max has 10,000 credits a month. |
| pstack version | Confirmed: still **v0.15.51**. The newest pstack change (`aa9d1df`, 3 December) added `/no-prose`, eval playbook controls and a `/reframe` recipe. |

## Conclusion

The same pattern repeats at every layer of this setup: a cheap, deterministic gate sits in front of an expensive judgment.

- The Stop hook checks `git status` before compiling anything.
- The kit watcher compares a stored SHA before calling Perplexity.
- A pull request sits in front of every merge.

That is Tan's trust pyramid read as a cost model: the cheaper and more certain a check is, the earlier it runs, and paid judgment only sees what survives. It also gives your budget a clear split. GitHub's runners do the checking for free, Perplexity does the research for cents, and Claude is spent only on writing code.

For a beginner, the strict lint configuration does double duty. Because each error message names the fix, the lints teach Rust at the exact moment a mistake happens. Combined with an agent that must explain new concepts and ask for your test cases, the guardrails are also the curriculum.

Three things to watch next:

- **Rust 1.101** should land around 24 December, judging by the six-week release cadence. It will be the first live test of the watcher.
- **Grok Build's `.cursor/` paths** are the main medium-term risk, since the rename hasn't touched them yet.
- **pstack** changes roughly weekly. Under this design, each change reaches you as a reviewable summary rather than a silent update.

## Ready-to-paste setup, in the order you run it

Part 1 is deliverable 3 (GitHub), Part 2 is deliverable 2 (maintenance automation) and Part 3 is deliverable 1 (project space). Run them top to bottom. Everything targets macOS or Linux; on Windows, work inside WSL. None of the scripts below has been run yet. The prompts make Claude Code run them and prove each one before you merge.

### Part 1 — GitHub setup (deliverable 3)

1. Install the GitHub CLI and jq (macOS).
```bash
brew install gh jq
```
   On Linux, use your package manager instead.
```bash
sudo apt install gh jq
```
2. Log in to GitHub. Choose GitHub.com → HTTPS → "Login with a web browser".
```bash
gh auth login
```
3. Let git use that login.
```bash
gh auth setup-git
```
4. Make a code folder and go to it.
```bash
mkdir -p ~/code && cd ~/code
```
5. Create the public kit repo.
```bash
gh repo create rust-agent-kit --public --add-readme --clone --description "Skills and references for my Rust coding agent"
```
6. Create the private homelab repo.
```bash
gh repo create homelab --private --add-readme --clone --description "My Rust home-lab tools"
```
7. Go into the kit.
```bash
cd ~/code/rust-agent-kit
```
8. Create the three labels the automation uses.
```bash
gh label create needs-review --color FBCA04 --description "Automation PR waiting for review" && gh label create research --color 1D76DB --description "Ask Perplexity to draft a kit change" && gh label create crate-bump --color 0E8A16 --description "Dependabot: breaking crate release"
```
9. Allow GitHub Actions to open PRs. (UNVERIFIED: if this fails, go to Settings → Actions → General, tick "Allow GitHub Actions to create and approve pull requests", then Save.)
```bash
gh api -X PUT "repos/{owner}/{repo}/actions/permissions/workflow" -f default_workflow_permissions=read -F can_approve_pull_request_reviews=true
```
10. Open the repo settings in your browser.
```bash
gh browse --settings
```
11. Click **Rules → Rulesets → New ruleset → New branch ruleset**.
12. Set the name to `main` and Enforcement status to **Active**.
13. Under Target branches, click **Add target → Include default branch**.
14. Tick **Restrict deletions**, **Block force pushes** and **Require a pull request before merging**. Set Required approvals to **0**.
15. Leave **Require status checks to pass** unticked. PRs opened by the automation might never get a check run.
16. Click **Create**.
17. In Perplexity, go to **Settings → API** and add a payment method or credit. Note whether a $5 monthly Pro credit appears.
18. On the same page, generate an API key and copy it.
19. Save the key as a kit secret (paste it when asked).
```bash
gh secret set PERPLEXITY_API_KEY
```
20. Open Notion's integrations page, create a new internal integration called `rust-agent-kit`, and copy its secret. (UI path UNVERIFIED.)
```text
https://www.notion.so/my-integrations
```
21. In Notion, open your **Tasks** database, then **••• → Connections**, and add `rust-agent-kit`.
22. Copy the database ID: the 32-character part of the database URL, before `?v=`.
23. Save the Notion token.
```bash
gh secret set NOTION_TOKEN
```
24. Save the database ID.
```bash
gh secret set NOTION_TASKS_DB_ID
```
25. Only if your Tasks title column isn't called "Name": set its real name (replace `Task`).
```bash
gh variable set NOTION_TITLE_PROP --body "Task"
```

### Part 2 — Kit repo and maintenance automation (deliverable 2)

1. Start Claude Code in the kit.
```bash
cd ~/code/rust-agent-kit && claude
```
2. Paste prompt 2a (skills, references, validator).
````text
Restate this task in your own words, list the files you will create, and wait for me to say "go". Don't edit anything before that.

Context: this repo (rust-agent-kit) is public. It holds the skills, subagents and references my Rust coding agent uses in Claude Code and Grok Build (formerly Cursor). My private repo "homelab" copies skills/ and agents/ from here with a script. Public means: no secrets, hostnames or IP addresses, ever.

Do this, in order:

1. Run `git checkout -b setup-skills`.

2. Vendor two BeautifulRust skills (MIT, https://github.com/morganlinton/BeautifulRust):
   - Clone it at depth 1 into a temp folder. Find the folders whose SKILL.md has `name: rust-best-practices` and `name: rust-review`. If either is missing, stop and tell me.
   - Copy each folder to skills/<name>/. If a SKILL.md links to files outside its own folder, copy those files into the skill folder and fix the links so each skill folder is self-contained.
   - Copy BeautifulRust's LICENSE into each folder as LICENSE-BeautifulRust.
   - Write vendor.lock.json: {"skills": {"<name>": {"repo": "morganlinton/BeautifulRust", "path": "<path upstream>", "commit": "<full sha>"}}}.
   - Write scripts/vendor.sh <sha> that repeats these steps for that upstream commit, with any link fix-ups done mechanically (no judgment), and rewrites the commit in vendor.lock.json. Running it twice with the same sha must change nothing. Make it executable.

3. Create skills/crate-notes/SKILL.md with exactly this content:
```markdown
---
name: crate-notes
description: Current versions and breaking changes for the Rust crates and toolchain used in my home-lab workspace, listed below. Use before adding a crate or writing code that calls one of them.
---
Your training data is older than these versions. Before writing code against a crate listed below, read its file.

Add crates with `cargo add <crate>`. Never type a version from memory.

## Files
- toolchain: [references/toolchain.md](references/toolchain.md)
- axum: [references/axum.md](references/axum.md)
- rand: [references/rand.md](references/rand.md)
- reqwest: [references/reqwest.md](references/reqwest.md)
- sqlx: [references/sqlx.md](references/sqlx.md)
```

4. Create those five files under skills/crate-notes/references/. Each file: first line `# <name> <version>`, then `## Use`, `## Breaking changes agents get wrong` (one line each, old → new), `## Sources`. At most 40 lines. Every fact ends with its source link. Use only these facts, plus what you read at the linked pages:
   - toolchain: Rust 1.100.1 is stable (27 Nov 2026), edition 2024. 1.100 added Cargo's unused_dependencies lint and the global-min-publish-age cooldown. https://blog.rust-lang.org/2026/11/12/Rust-1.100.0/
   - axum 0.8: routes are /{id} and /{*rest}; the old /:id and /*rest syntax panics at startup; handlers must be Sync; the Host extractor moved to axum-extra; Option<Path<T>> no longer swallows errors. https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md
   - rand 0.10 (after 0.9): thread_rng() → rng(), gen → random, gen_range → random_range, distributions → distr, Standard → StandardUniform, Rng → RngExt, OsRng → SysRng, choose_multiple → sample, from_os_rng removed, make_rng() added. https://github.com/rust-random/rand/blob/master/CHANGELOG.md
   - reqwest 0.13: rustls is the default TLS; feature rustls-tls renamed rustls; query and form are opt-in features. https://github.com/seanmonstar/reqwest/blob/master/CHANGELOG.md
   - sqlx 0.9: query*() functions take impl SqlSafeStr, so format!-built SQL no longer compiles as before; minimum Rust 1.94; combined runtime+TLS features removed. https://github.com/launchbadge/sqlx/blob/main/CHANGELOG.md

5. Create agents/rust-reviewer.md with exactly this content:
```markdown
---
name: rust-reviewer
description: Read-only Rust reviewer. Use after changing Rust code and before saying done, for a second opinion on the diff.
tools: Read, Grep, Glob, Bash
skills: [rust-review]
---
Review the current changes (`git diff` and `git diff --staged`). Never edit files.

1. Run `scripts/verify.sh` and report PASS or the first failing lines.
2. Apply the rust-review skill to the changed code only.
3. Report at most 8 findings, most severe first, each as `file:line — rule — fix`. Cover correctness, panics, error handling, needless clones, and tests that no longer test behavior. Skip anything clippy already reports.
4. If a finding repeats an earlier mistake, say so and name the check (lint, clippy.toml entry, test or script) that would stop it for good.
```

6. Create scripts/validate.py (Python 3 standard library only). It prints one line per problem, naming the file and the fix, and exits 1 when:
   a. a folder in skills/ has no SKILL.md, or its frontmatter name differs from the folder name, or description is missing or longer than 1024 characters (handle folded > and | YAML values);
   b. a skill NOT listed in vendor.lock.json has a SKILL.md over 150 lines, or a references/*.md file over 60 lines;
   c. a relative Markdown link under skills/ or agents/ points to a missing file;
   d. a .md file in skills/crate-notes/references/ (names may use a-z, 0-9, - and _) is not linked from skills/crate-notes/SKILL.md;
   e. a skill listed in vendor.lock.json has no folder;
   f. any file outside .git/, outside vendored skill folders, and other than scripts/validate.py itself contains a private IPv4 address (10.x.x.x, 172.16–31.x.x, 192.168.x.x) or the text a private key header, or an api_key or token assignment (the exact patterns live in scripts/validate.py).
   Otherwise it prints VALIDATE OK and exits 0.

7. Prove the validator works: make one throwaway change per rule a–f, run `python3 scripts/validate.py`, show me each failure line, then undo every throwaway change. Run it once more and show VALIDATE OK.

8. Replace README.md with 5 lines: what this repo is; that homelab copies skills/ and agents/ with scripts/sync-kit.sh; that it is public, so nothing private goes in; that automation PRs need my review; that vendored skills come from BeautifulRust under MIT.

9. Commit, push the branch, and open a PR with `gh pr create --fill`. Don't merge.

10. Reply with: the file tree, the validator output from step 7, and anything you could not verify.
````
3. Read Claude's restatement. If it's right, reply:
```text
go
```
4. When it finishes, open the PR.
```bash
gh pr view --web
```
5. Read the diff, then merge.
```bash
gh pr merge --squash --delete-branch
```
6. Update your local main.
```bash
git checkout main && git pull
```
7. Paste prompt 2b (automation). The files marked SKETCH contain unverified API field names; the first live run checks them.
````text
Restate this task in your own words, list the files you will create, and wait for me to say "go".

Context: add the maintenance automation to rust-agent-kit. Design: a free daily check (no LLM) in GitHub Actions, plus two event triggers: a merged Dependabot bump, and an issue I label "research". Perplexity's API runs only when something changed. Every change arrives as a PR labelled needs-review that I merge. Claude is never used by the automation.

1. Run `git checkout main && git pull && git checkout -b setup-automation`.

2. Create these files with exactly this content.

.github/dependabot.yml
```yaml
# UNVERIFIED: how Dependabot treats a Cargo.toml with no Cargo.lock. Check the first week's PRs.
version: 2
updates:
  - package-ecosystem: "cargo"
    directory: "/tracked-crates"
    schedule:
      interval: "weekly"
    labels: ["crate-bump"]
    ignore:
      - dependency-name: "*"
        update-types: ["version-update:semver-patch"]
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
```

tracked-crates/Cargo.toml
```toml
# Crates my agent must know. Requirements are major-only for 1.x+ and minor for 0.x,
# so Dependabot opens a PR only when a breaking release appears.
[package]
name = "tracked-crates"
version = "0.0.0"
edition = "2024"
publish = false

[dependencies]
anyhow = "1"
axum = "0.8"
clap = "4"
rand = "0.10"
reqwest = "0.13"
rusqlite = "0.44"
serde = "1"
sqlx = "0.9"
thiserror = "2"
tokio = "1"
tower-http = "0.7"
tracing = "0.1"
tracing-subscriber = "0.3"
```

tracked-crates/src/lib.rs
```rust
```

.github/workflows/validate.yml
```yaml
name: validate
on:
  pull_request:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v6
      - run: python3 scripts/validate.py
```

.github/workflows/update.yml
```yaml
name: update
on:
  schedule:
    - cron: "17 6 * * *"             # daily free check, 06:17 UTC; no LLM unless something changed
  push:
    branches: [main]
    paths: ["tracked-crates/Cargo.toml"]   # a merged Dependabot bump is the event
  issues:
    types: [labeled]                  # labelling an issue "research" is the event
  workflow_dispatch:
permissions:
  contents: write
  pull-requests: write
  issues: write
concurrency:
  group: kit-update
  cancel-in-progress: false
jobs:
  update:
    if: github.event_name != 'issues' || github.event.label.name == 'research'
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v6
        with:
          fetch-depth: 2
      - name: Run the watcher
        env:
          GH_TOKEN: ${{ github.token }}
          PERPLEXITY_API_KEY: ${{ secrets.PERPLEXITY_API_KEY }}
          NOTION_TOKEN: ${{ secrets.NOTION_TOKEN }}
          NOTION_TASKS_DB_ID: ${{ secrets.NOTION_TASKS_DB_ID }}
          NOTION_TITLE_PROP: ${{ vars.NOTION_TITLE_PROP }}
          EVENT: ${{ github.event_name }}
          ISSUE_NUMBER: ${{ github.event.issue.number }}
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          case "$EVENT" in
            push)   python3 watch/watch.py crates ;;
            issues) python3 watch/watch.py research "$ISSUE_NUMBER" ;;
            *)      python3 watch/watch.py daily ;;
          esac
```

watch/watch.py
```python
#!/usr/bin/env python3
"""rust-agent-kit watcher. Python 3 standard library only.

  seed          record current upstream values (no LLM, no PR); run once by hand
  daily         free check of upstream sources; Perplexity runs only on a change
  crates        tracked-crates/Cargo.toml changed on main (a merged Dependabot bump)
  research N    issue N was labelled "research"

SKETCH, not yet run. UNVERIFIED parts are marked: the Perplexity Agent API
response fields and the Notion API version header.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "watch" / "state"
PROMPTS = ROOT / "watch" / "prompts"
INDEX = ROOT / "skills" / "crate-notes" / "SKILL.md"
UA = {"User-Agent": "rust-agent-kit-watch"}
SYNC = "- [ ] Then in homelab: `scripts/sync-kit.sh`"


def run(*args):
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"{' '.join(args)} failed:\n{result.stderr}")
    return result.stdout.strip()


def fetch_json(url, headers=None, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.load(resp)


def github(path):
    return fetch_json(f"https://api.github.com/{path}", {
        "Authorization": f"Bearer {os.environ['GH_TOKEN']}",
        "Accept": "application/vnd.github+json"})


# ---- upstream checks: each returns (current value, context for the prompt) ----

def rust_release(_old):
    req = urllib.request.Request("https://blog.rust-lang.org/feed.xml", headers=UA)
    with urllib.request.urlopen(req, timeout=60) as resp:
        feed = ET.parse(resp).getroot()
    ns = {"a": "http://www.w3.org/2005/Atom"}
    for entry in feed.findall("a:entry", ns):
        title = (entry.findtext("a:title", "", ns) or "").strip()
        if title.startswith("Announcing Rust "):
            link = entry.find("a:link", ns)
            return title, f"{title}: {link.get('href', '') if link is not None else ''}"
    return None, ""


def commits(repo, path, old):
    items = github(f"repos/{repo}/commits?per_page=30" + (f"&path={path}" if path else ""))
    if not items:
        return None, ""
    lines = []
    for item in items:
        if item["sha"] == old:
            break
        lines.append(f"- {item['commit']['message'].splitlines()[0]} ({item['html_url']})")
    return items[0]["sha"], "\n".join(lines)


SOURCES = {  # name: (check, action, file Perplexity may edit)
    "rust-release": (rust_release, "edit", "skills/crate-notes/references/toolchain.md"),
    "pstack": (lambda old: commits("cursor/plugins", "pstack", old), "summary", None),
    "beautifulrust": (lambda old: commits("morganlinton/BeautifulRust", None, old), "revendor", None),
}


# ---- Perplexity, PRs, Notion ----

def perplexity(prompt_file, **fields):
    prompt = (PROMPTS / prompt_file).read_text()
    for key, value in fields.items():
        prompt = prompt.replace("{{" + key + "}}", value)
    reply = fetch_json("https://api.perplexity.ai/v1/agent", {
        "Authorization": f"Bearer {os.environ['PERPLEXITY_API_KEY']}",
        "Content-Type": "application/json"},
        {"model": "perplexity/sonar", "input": prompt, "max_output_tokens": 2000})
    # UNVERIFIED: assumes a Responses-style reply. If the first live run stops here,
    # read the printed keys in the job log and fix these lines.
    text = reply.get("output_text") or "\n".join(
        part.get("text", "")
        for item in reply.get("output", []) if item.get("type") == "message"
        for part in item.get("content", []) if part.get("type") == "output_text")
    if not text.strip():
        sys.exit(f"Perplexity reply had no text. Top-level keys: {sorted(reply)}")
    return text.strip()


def notion_task(title, url):
    token, db = os.environ.get("NOTION_TOKEN"), os.environ.get("NOTION_TASKS_DB_ID")
    if not token or not db:
        return
    title_prop = os.environ.get("NOTION_TITLE_PROP") or "Name"
    # UNVERIFIED: Notion-Version value and the database_id parent; check Notion's API docs.
    fetch_json("https://api.notion.com/v1/pages", {
        "Authorization": f"Bearer {token}", "Notion-Version": "2022-06-28",
        "Content-Type": "application/json"}, {
        "parent": {"database_id": db},
        "properties": {title_prop: {"title": [{"text": {"content": f"Review kit PR: {title}"}}]}},
        "children": [{"object": "block", "type": "paragraph", "paragraph": {"rich_text": [
            {"type": "text", "text": {"content": url, "link": {"url": url}}}]}}]})


def already_handled(branch):
    return run("gh", "pr", "list", "--head", branch, "--state", "all",
               "--json", "number", "--jq", "length") not in ("", "0")


def start_branch(branch):
    run("git", "fetch", "-q", "origin", "main")
    run("git", "checkout", "-q", "-B", branch, "origin/main")


def link_in_index(target):
    m = re.fullmatch(r"skills/crate-notes/references/([a-z0-9_-]+)\.md", target)
    if not m:
        return []
    line = f"- {m.group(1)}: [references/{m.group(1)}.md](references/{m.group(1)}.md)"
    text = INDEX.read_text()
    if line not in text:
        INDEX.write_text(text.rstrip("\n") + "\n" + line + "\n")
    return [str(INDEX.relative_to(ROOT))]


def open_pr(branch, title, body, files):
    subprocess.run(["python3", "scripts/validate.py"], cwd=ROOT, check=True)  # stop the line
    run("git", "add", "--", *files)
    run("git", "commit", "-q", "-m", title)
    run("git", "push", "-q", "-u", "origin", branch)
    url = run("gh", "pr", "create", "--base", "main", "--head", branch,
              "--title", title, "--body", body, "--label", "needs-review")
    notion_task(title, url)
    print(url)


def pr_body(what, perplexity_read, after_merge):
    return (f"## What changed upstream\n{what}\n\n## Perplexity's read\n{perplexity_read}\n\n"
            "## Your review\n- [ ] Check every changed line against its link\n"
            f"- [ ] Merge, or close to reject\n{after_merge}\n")


# ---- modes ----

def seed():
    STATE.mkdir(parents=True, exist_ok=True)
    for name, (check, _, _) in SOURCES.items():
        current, _ = check("")
        (STATE / f"{name}.txt").write_text((current or "") + "\n")
        print(name, current)


def daily():
    for name, (check, action, target) in SOURCES.items():
        state = STATE / f"{name}.txt"
        old = state.read_text().strip() if state.exists() else ""
        current, context = check(old)
        if not current or current == old:
            continue  # nothing new: no LLM call, no PR
        branch = f"kit/{name}-{hashlib.sha1(current.encode()).hexdigest()[:8]}"
        if already_handled(branch):
            continue
        start_branch(branch)
        files = [str(state.relative_to(ROOT))]
        if action == "edit":
            path = ROOT / target
            reply = perplexity("update-reference.md", SOURCE=name, CHANGES=context,
                               FILE=target, CURRENT=path.read_text())
            read = "No change needed; merge to record that you saw it."
            if reply != "NO_CHANGE":
                path.write_text(reply + "\n")
                files.append(target)
                read = f"Drafted an update to {target}."
            after = (SYNC + "\n- [ ] Ask Claude Code in homelab to bump rust-toolchain.toml "
                     "and rust-version, run scripts/verify.sh, and fix new lint warnings")
        else:
            if action == "revendor":
                run("scripts/vendor.sh", current)
                files += ["skills", "vendor.lock.json"]
            read = perplexity("summarize-commits.md", SOURCE=name, COMMITS=context)
            after = SYNC if action == "revendor" else (
                "- [ ] Claude Code: `claude plugin update pstack@cursor-plugins`\n"
                "- [ ] Grok Build: update the pstack plugin")
        state.write_text(current + "\n")
        open_pr(branch, f"kit: {name} changed", pr_body(context, read, after), files)


def crates():
    diff = run("git", "diff", "HEAD~1", "HEAD", "--unified=0", "--", "tracked-crates/Cargo.toml")
    changed = [(c, v) for c, v in re.findall(r'^\+([a-z0-9_-]+)\s*=\s*"([^"]+)"', diff, re.M)
               if c not in ("name", "version", "edition")]
    for crate, req in changed:
        target = f"skills/crate-notes/references/{crate}.md"
        branch = f"kit/crate-{crate}-{req}"
        if already_handled(branch):
            continue
        start_branch(branch)
        info = fetch_json(f"https://crates.io/api/v1/crates/{crate}").get("crate", {})
        context = (f"{crate} requirement is now \"{req}\". Newest stable on crates.io: "
                   f"{info.get('max_stable_version')}. Repository: {info.get('repository')}")
        path = ROOT / target
        reply = perplexity("update-reference.md", SOURCE=f"crate {crate}", CHANGES=context,
                           FILE=target, CURRENT=path.read_text() if path.exists() else "(new file)")
        if reply == "NO_CHANGE":
            continue
        path.write_text(reply + "\n")
        open_pr(branch, f"kit: notes for {crate} {req}",
                pr_body(context, f"Drafted {target}.", SYNC), [target, *link_in_index(target)])


def research(number):
    issue = github(f"repos/{os.environ['GITHUB_REPOSITORY']}/issues/{number}")
    title, body = issue["title"], issue.get("body") or ""
    target = title.split(":", 1)[0].strip()
    vendored = json.loads((ROOT / "vendor.lock.json").read_text())["skills"]
    if (not re.fullmatch(r"skills/[a-z0-9-]+/references/[a-z0-9_-]+\.md", target)
            or target.split("/")[1] in vendored):
        sys.exit("Issue title must start with a reference file in a kit skill you own, then a "
                 f"colon, e.g. 'skills/crate-notes/references/tokio.md: ...'. Got: {target!r}")
    branch = f"kit/research-{number}"
    if already_handled(branch):
        return
    start_branch(branch)
    path = ROOT / target
    reply = perplexity("update-reference.md", SOURCE=f"issue #{number}",
                       CHANGES=f"{title}\n\n{body}", FILE=target,
                       CURRENT=path.read_text() if path.exists() else "(new file)")
    if reply == "NO_CHANGE":
        print("Perplexity found nothing to change.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(reply + "\n")
    open_pr(branch, f"kit: {title[:70]}", pr_body(f"Closes #{number}", f"Drafted {target}.", SYNC),
            [target, *link_in_index(target)])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "daily"
    if mode == "research":
        research(sys.argv[2])
    else:
        {"seed": seed, "daily": daily, "crates": crates}[mode]()
```

watch/prompts/update-reference.md
```markdown
You maintain one reference file that an AI coding agent reads before writing Rust for a beginner's home-lab tools (CLIs and small services on Linux).

What changed ({{SOURCE}}):
{{CHANGES}}

File: {{FILE}}
Current content:
<<<
{{CURRENT}}
>>>

1. Read primary sources first: the official release post, the crate's CHANGELOG in its repository, or docs.rs. Use other sites only to find primary sources.
2. Decide whether anything changes how the agent should write code: a new version to use, renamed or removed APIs, new default features, new or renamed Clippy lints, a new minimum Rust version.
3. If nothing changes, reply with exactly NO_CHANGE.
4. Otherwise reply with the complete new file:
   - First line: `# <crate or topic> <current version>`.
   - Sections, in order: `## Use`, `## Breaking changes agents get wrong` (one line each, old → new), `## Sources`.
   - Keep existing lines that are still true. Change only what the new facts require.
   - End every fact with its primary-source link on the same line. No [1]-style citation markers.
   - At most 40 lines. No guesses. No commit hashes. Nothing that `cargo clippy` already enforces.

Reply with only NO_CHANGE or the file. No preamble. No code fences around the file.
```

watch/prompts/summarize-commits.md
```markdown
These commits landed in {{SOURCE}} since my last review:
{{COMMITS}}

Context: I build Rust home-lab tools with Claude Code and Grok Build (formerly Cursor). From pstack I use poteto-mode, in-your-own-words, teach, how, bro, tdd, correct, reflect, no-prose, create-verification-skill and maintain-verification-skill. From BeautifulRust I use rust-best-practices and rust-review.

Open the commit links. Reply with at most 8 bullets, newest first. Each bullet: what changed, in plain words, then one tag: [changes a skill I use], [new skill or command], [Cursor/Grok-only], or [no effect on me]. Last line: "Breaking for me: yes" or "Breaking for me: no", plus why in one sentence. Use only what the commits and the files they touch say. No preamble.
```

3. Make the scripts executable: `chmod +x watch/watch.py scripts/vendor.sh`.
4. Seed the state files (no LLM, no PR): `GH_TOKEN=$(gh auth token) python3 watch/watch.py seed`. Show me the output. The beautifulrust value must equal the commit in vendor.lock.json; if not, run `scripts/vendor.sh <that value>` and tell me.
5. Run `python3 -m py_compile watch/watch.py`. If actionlint is installed, run it too.
6. Run `python3 scripts/validate.py`.
7. Read watch.py and fix real bugs you find, telling me each change. Leave the two blocks marked UNVERIFIED as they are; the first live run checks them.
8. Commit, push the branch, and open a PR with `gh pr create --fill`. Don't merge.
9. Reply with: the seed output, the validate output, and the bugs you fixed.
````
8. Read the restatement, then reply:
```text
go
```
9. Open the PR.
```bash
gh pr view --web
```
10. Read the diff, then merge.
```bash
gh pr merge --squash --delete-branch
```
11. Update your local main.
```bash
git checkout main && git pull
```
12. Run the daily check once by hand.
```bash
gh workflow run update.yml
```
13. Watch it. Expect a green run and no PR, because nothing has changed since the seed.
```bash
gh run watch
```
14. Test the Perplexity path with a research issue.
```bash
gh issue create --title "skills/crate-notes/references/tokio.md: current tokio 1.x guidance for small services" --body "Primary source: https://github.com/tokio-rs/tokio/blob/master/tokio/CHANGELOG.md" --label research
```
15. Watch the run. If no run starts, remove the `research` label on the issue and add it again.
```bash
gh run watch
```
16. If the run stops with "Perplexity reply had no text", copy the printed keys, then in Claude Code in the kit, paste:
```text
The update workflow stopped in watch/watch.py perplexity() with "Perplexity reply had no text" and these top-level keys: <paste keys>. Fix only the lines marked UNVERIFIED in perplexity() to read the reply text, using Perplexity's Agent API docs. Open a PR.
```
17. Open the PR the automation created and check that a Notion task appeared.
```bash
gh pr list --label needs-review --web
```
18. Merge it if every line checks out against its link; otherwise close it.
19. In Perplexity, create one weekly Task (or, if your app shows only Computer **Automations**, a weekly Automation, which uses your weekly Computer meter) with this prompt:
```text
Scan the last 7 days only. I run an AI coding agent (Claude Code and Grok Build, formerly Cursor) that writes Rust for my home-lab tools, using Lauren Tan's pstack skills and the BeautifulRust skills.

Check first: blog.rust-lang.org, this-week-in-rust.org, github.com/rust-lang/rust-clippy/blob/master/CHANGELOG.md, github.com/cursor/plugins/tree/main/pstack, github.com/morganlinton/BeautifulRust, code.claude.com/docs, docs.grok.com/build.

Report only items that would change how I set up or instruct the agent: Claude Code or Grok Build changes to skills, hooks, subagents or AGENTS.md handling; new pstack or BeautifulRust skills; Clippy lints worth turning on; breaking releases of clap, tokio, axum, reqwest, serde, rand, sqlx, rusqlite, thiserror, anyhow or tracing.

Format: at most 5 items. Each item: one line on what changed, the primary-source link, and "Kit file: skills/<skill>/references/<name>.md" or "Homelab config: <file>". If nothing qualifies, reply exactly: Nothing this week.
```
20. Each week, for any "Kit file" item, open an issue in the GitHub app. Make the title the file path, a colon, then what changed; paste the link in the body; add the label `research`.
21. For any "Homelab config" item, add a Notion task for your next Claude Code session.

### Part 3 — Project space in Claude Code and Grok Build (deliverable 1)

1. Install Rust.
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```
2. Open a new terminal window so `cargo` is on your PATH.
3. Install the test runner and the supply-chain checker. This takes a few minutes.
```bash
cargo install --locked cargo-nextest cargo-deny
```
4. Check your Claude Code version. It must be 2.1.277 or later.
```bash
claude --version
```
5. If it's older, update. Then start Claude Code once and type `/exit`, because the first session after an upgrade from v2.1.276 or earlier may skip AGENTS.md ([Claude Code memory docs](https://code.claude.com/docs/en/memory)).
```bash
claude update
```
6. Start Claude Code in homelab.
```bash
cd ~/code/homelab && claude
```
7. Add the pstack marketplace.
```text
/plugin marketplace add cursor/plugins
```
8. Install pstack.
```text
/plugin install pstack@cursor-plugins
```
9. Install the Rust language server plugin. If the name isn't found, search "rust-analyzer" under `/plugin`.
```text
/plugin install rust-analyzer-lsp@claude-plugins-official
```
10. If superpowers is installed, open `/plugin`, select it and disable it for this project. (Per-project disable is unverified; if only a global switch exists, keep superpowers off while you work here.) Don't disable the built-in plugin that reads AGENTS.md; turning it off makes Claude Code read CLAUDE.md only.
```text
/plugin
```
11. Set pstack's models. Accept the defaults, and say "later" to the verification-skill offer. If your Claude usage runs short, re-run this and lower the delegate effort.
```text
/pstack:setup-pstack
```
12. Paste the setup prompt.
````text
Restate this task in your own words, list every file you will create, and wait for me to say "go". Don't edit anything before that.

Context: I have never written Rust. This private repo (homelab) will hold my home-lab tools as one Cargo workspace. It must work the same in Claude Code and Grok Build (formerly Cursor). Rules live in the compiler, lints and scripts, not in prose: AGENTS.md stays short and is mostly a table pairing each rule with what enforces it. My public skills repo is rust-agent-kit under my GitHub login (`gh api user -q .login`).

Do this, in order. Use file contents exactly where given.

1. Check the tools and stop if one is missing (tell me the install command): `rustup --version`, `cargo nextest --version` (need 0.9.150 or later), `cargo deny --version`, `jq --version`, `gh --version`.

2. Create these files exactly.

rust-toolchain.toml
```toml
[toolchain]
channel = "1.100.1"
components = ["clippy", "rustfmt", "rust-analyzer"]
profile = "minimal"
```

Cargo.toml
```toml
[workspace]
resolver = "3"
members = ["crates/*", "tools/*"]

[workspace.package]
edition = "2024"
rust-version = "1.100"
version = "0.1.0"

[workspace.lints.rust]
unsafe_code = "forbid"

[workspace.lints.clippy]
unwrap_used = "warn"
expect_used = "warn"
panic = "warn"
todo = "warn"
unimplemented = "warn"
unreachable = "warn"
indexing_slicing = "warn"
string_slice = "warn"
get_unwrap = "warn"
unwrap_in_result = "warn"
panic_in_result_fn = "warn"
let_underscore_must_use = "warn"
let_underscore_future = "warn"
unused_result_ok = "warn"
map_err_ignore = "warn"
dbg_macro = "warn"
print_stdout = "warn"
print_stderr = "warn"
await_holding_lock = "warn"
large_futures = "warn"
clone_on_ref_ptr = "warn"
allow_attributes = "warn"
allow_attributes_without_reason = "warn"

[workspace.lints.cargo]
unused_dependencies = "deny"
```

clippy.toml
```toml
allow-unwrap-in-tests = true
allow-expect-in-tests = true
allow-panic-in-tests = true
allow-indexing-slicing-in-tests = true
allow-dbg-in-tests = true
allow-print-in-tests = true

disallowed-methods = [
  { path = "std::process::exit", reason = "Return std::process::ExitCode from main so cleanup and log flushes run" },
  { path = "std::thread::sleep", reason = "Blocks the async runtime. Use tokio::time::sleep(d).await", replacement = "tokio::time::sleep" },
  { path = "std::env::var", reason = "Read settings through homelab_core::config::env_var; don't scatter env lookups" },
]
```

deny.toml
```toml
[graph]
all-features = true

[advisories]
unmaintained = "all"
unsound = "all"
ignore = []

[licenses]
allow = ["MIT", "Apache-2.0", "BSD-3-Clause", "ISC", "Unicode-3.0", "Zlib"]
confidence-threshold = 0.93

[bans]
multiple-versions = "warn"
wildcards = "deny"

[sources]
unknown-registry = "deny"
unknown-git = "deny"
```

.cargo/config.toml
```toml
[registry]
global-min-publish-age = "3 days"
```

.gitignore (add these lines if missing)
```text
/target
.claude/settings.local.json
```

3. Create crates/homelab-core with `cargo new --lib --vcs none crates/homelab-core`, and tools/labinfo with `cargo new --vcs none tools/labinfo`. Make each member's Cargo.toml start like this (with its own name) and end with the [lints] block:
```toml
[package]
name = "labinfo"
version.workspace = true
edition.workspace = true
rust-version.workspace = true

[lints]
workspace = true
```

4. In homelab-core, write:
   - an `output` module, the only code allowed to print: `line(&str)` to stdout and `error(&str)` to stderr, with `#![expect(clippy::print_stdout, clippy::print_stderr, reason = "the single output module")]` at its top;
   - a `config` module with `env_var(name: &str) -> Option<String>`, the only caller of std::env::var, under `#[expect(clippy::disallowed_methods, reason = "the single place that reads env vars")]`;
   - an `Error` enum using thiserror;
   - one unit test.

5. In labinfo, use clap derive. `labinfo` prints the OS, the CPU architecture and the available CPU count through homelab_core::output. main returns `anyhow::Result<std::process::ExitCode>`.

6. Add dependencies only with `cargo add` (never type versions): thiserror to homelab-core; clap with feature derive, and anyhow, to labinfo; homelab-core to labinfo as a path dependency.

7. Create these scripts exactly and `chmod +x` each one.

scripts/verify.sh
```bash
#!/usr/bin/env bash
# The one definition of "done". The Stop hook and CI run this same script.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
fail() { printf 'VERIFY FAILED: %s\n' "$1" >&2; exit 1; }

for f in crates/*/Cargo.toml tools/*/Cargo.toml; do
  [ -e "$f" ] || continue
  grep -A1 '^\[lints\]' "$f" | grep -q 'workspace *= *true' \
    || fail "$f needs '[lints]' then 'workspace = true' on the next line (copy from tools/labinfo/Cargo.toml)"
done
for f in crates/*/Cargo.toml; do
  [ -e "$f" ] || continue
  if grep -q '^anyhow' "$f"; then fail "$f: libraries return a thiserror enum; anyhow is only for tools/*"; fi
done
if [ -f .claude/kit.lock ]; then
  [ "$(scripts/kit-hash.sh)" = "$(awk '$1=="hash"{print $2}' .claude/kit.lock)" ] \
    || fail "files copied from rust-agent-kit were edited here; change them in the kit, then run scripts/sync-kit.sh"
fi

cargo fmt --all --check || fail "formatting: run cargo fmt --all"
cargo clippy --workspace --all-targets --locked -q -- -D warnings || fail "clippy: each message above names the fix"
cargo nextest run --workspace --locked || fail "tests"
cargo test --doc --workspace --locked -q || fail "doctests"
echo "VERIFY OK"
```

scripts/kit-hash.sh
```bash
#!/usr/bin/env bash
# One hash over every file copied from rust-agent-kit (paths listed in .claude/kit.lock).
set -euo pipefail
export LC_ALL=C
cd "$(git rev-parse --show-toplevel)"
awk '$1=="path"{print $2}' .claude/kit.lock \
  | xargs -I{} find {} -type f ! -name .DS_Store \
  | sort | xargs shasum -a 256 | shasum -a 256 | cut -d' ' -f1
```

scripts/sync-kit.sh
```bash
#!/usr/bin/env bash
# Copy skills/ and agents/ from rust-agent-kit into .claude/. Run after a kit PR merges.
set -euo pipefail
export LC_ALL=C
root="$(git rev-parse --show-toplevel)"; cd "$root"
owner="${KIT_OWNER:-$(gh api user -q .login)}"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
git clone -q --depth 1 "https://github.com/$owner/rust-agent-kit" "$tmp/kit"
lock=.claude/kit.lock
if [ -f "$lock" ]; then awk '$1=="path"{print $2}' "$lock" | while read -r p; do rm -rf "$p"; done; fi
mkdir -p .claude/skills .claude/agents
{
  echo "commit $(git -C "$tmp/kit" rev-parse HEAD)"
  for d in "$tmp"/kit/skills/*/; do n="$(basename "$d")"; cp -R "${d%/}" ".claude/skills/$n"; echo "path .claude/skills/$n"; done
  for f in "$tmp"/kit/agents/*.md; do n="$(basename "$f")"; cp "$f" ".claude/agents/$n"; echo "path .claude/agents/$n"; done
} > "$lock.tmp"
mv "$lock.tmp" "$lock"
echo "hash $(scripts/kit-hash.sh)" >> "$lock"
echo "Synced kit $(head -n1 "$lock"). Review with: git diff --stat .claude"
```

scripts/agent-hooks/fmt.sh
```bash
#!/usr/bin/env bash
# After an edit: format Rust. Never blocks. Claude Code PostToolUse, or Grok Build afterFileEdit (arg "cursor").
set -uo pipefail
input=$(cat)
file=$(printf '%s' "$input" | jq -r '.tool_input.file_path // .file_path // empty')
case "$file" in *.rs) ;; *) exit 0 ;; esac
root="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel)}"
cd "$root" || exit 0
mkdir -p target && echo "$(date '+%F %T') fmt ${1:-claude} $file" >> target/agent-hooks.log
cargo fmt --all -q >/dev/null 2>&1 || true
exit 0
```

scripts/agent-hooks/stop-verify.sh
```bash
#!/usr/bin/env bash
# Before the agent stops: run scripts/verify.sh if Rust-relevant files changed.
# Claude Code: exit 2 + stderr keeps it working. Grok Build (arg "cursor"): JSON followup_message.
set -uo pipefail
mode="${1:-claude}"
cat >/dev/null
root="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel)}"
cd "$root" || exit 0
mkdir -p target && echo "$(date '+%F %T') stop $mode" >> target/agent-hooks.log
[ -z "$(git status --porcelain -- '*.rs' '*.toml' Cargo.lock .claude)" ] && exit 0
count=target/.stop-failures
if out=$(scripts/verify.sh 2>&1); then rm -f "$count"; exit 0; fi
n=$(( $(cat "$count" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$count"
if [ "$n" -gt 3 ]; then rm -f "$count"; exit 0; fi
msg="scripts/verify.sh failed (try $n of 3). Fix this before you stop:
$(printf '%s\n' "$out" | tail -n 60)"
if [ "$mode" = cursor ]; then jq -n --arg m "$msg" '{followup_message: $m}'; exit 0; fi
printf '%s\n' "$msg" >&2
exit 2
```

8. Create .claude/settings.json exactly. Then check the permissions rule against your own settings documentation and fix only its syntax if it's wrong.
```json
{
  "permissions": {
    "deny": ["Bash(git push:*)"]
  },
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit",
        "hooks": [{ "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/scripts/agent-hooks/fmt.sh" }]
      }
    ],
    "Stop": [
      {
        "hooks": [{ "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/scripts/agent-hooks/stop-verify.sh" }]
      }
    ]
  }
}
```

9. Run `scripts/sync-kit.sh`. It copies skills and agents from rust-agent-kit into .claude/ and writes .claude/kit.lock.

10. Create AGENTS.md exactly. Do not create CLAUDE.md or CLAUDE.local.md; either one stops Claude Code from reading AGENTS.md.
```markdown
# homelab

Rust workspace for my home-lab tools: shared code in `crates/`, one binary per tool in `tools/`. I'm learning Rust.

## Commands
- Done means `scripts/verify.sh` prints `VERIFY OK`. Show that output before saying done.
- Add a dependency: `cargo add -p <package> <crate>`. Never type a version from memory.
- New tool: `cargo new --vcs none tools/<name>`, then copy the `[package]` inheritance and `[lints]` block from `tools/labinfo/Cargo.toml`.
- Skills and agents listed in `.claude/kit.lock` come from rust-agent-kit. Don't edit them here.

## How to work
1. Restate my ask in your own words and wait for my OK before editing.
2. Make the smallest change that works. No new traits, generics or modules unless I ask.
3. For new behavior, propose 2–3 test cases (input → expected) and let me edit them before you implement.
4. When you use a Rust concept for the first time in this repo, explain it in two sentences in your reply, not in a code comment.
5. If I correct the same kind of mistake twice, propose a check (lint, clippy.toml entry, test or script) and a new row below, instead of more text here.

## Rules and what enforces them
| Rule | Enforced by |
|---|---|
| No panics on real input (`unwrap`, `expect`, `panic!`, indexing) | clippy lints in `Cargo.toml`, `-D warnings` |
| No stubs (`todo!`, `unimplemented!`) | clippy `todo`, `unimplemented` |
| No `unsafe` | `unsafe_code = "forbid"` |
| Exceptions use `#[expect(lint, reason = "...")]`, never bare `#[allow]` | clippy `allow_attributes`, `allow_attributes_without_reason` |
| All printing goes through `homelab_core::output` | clippy `print_stdout`, `print_stderr` |
| No `std::thread::sleep`, `std::process::exit`, or `std::env::var` outside `homelab_core::config` | `clippy.toml` `disallowed-methods` |
| Every crate uses the workspace lints | `scripts/verify.sh` |
| Libraries use a `thiserror` enum; only `tools/*` use `anyhow` | `scripts/verify.sh` |
| Kit skills are changed in rust-agent-kit, not here | `scripts/verify.sh` (kit hash) |
| No unused or risky dependencies | `unused_dependencies = "deny"`; `cargo deny check` in CI |
| The agent never pushes | `.claude/settings.json` deny rule (Claude Code only) |
```

11. Create .github/workflows/ci.yml exactly.
```yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:
  schedule:
    - cron: "23 7 * * 1"   # Mondays: catch new RustSec advisories even when no code changed
  workflow_dispatch:
permissions:
  contents: read
env:
  CARGO_TERM_COLOR: always
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v6
      - name: Install the toolchain pinned in rust-toolchain.toml
        run: rustup toolchain install   # UNVERIFIED on current rustup; fallback: rustup toolchain install 1.100.1 --component clippy,rustfmt
      - uses: Swatinem/rust-cache@v2
      - uses: taiki-e/install-action@v2
        with:
          tool: cargo-nextest,cargo-deny
      - run: scripts/verify.sh
      - run: cargo deny check
```

12. Run `scripts/verify.sh` and `cargo deny check`. Fix the code, not the checks, until both pass. If a check itself is broken (not the code), tell me before you change it. If a lint name is unknown on this toolchain, tell me; don't delete it silently. If cargo deny reports a license not in deny.toml, add it only if it's permissive, and tell me.

13. Prove the checks bite. One at a time: make the throwaway change, run `scripts/verify.sh`, show me the failure line, then undo it.
    a. In labinfo's main, add `let _n = "5".parse::<u8>().unwrap();`.
    b. Add `fn later() -> u8 { todo!() }` to labinfo and call it from main.
    c. Delete the [lints] block from tools/labinfo/Cargo.toml.
    d. Add `anyhow = "1"` under [dependencies] in crates/homelab-core/Cargo.toml by hand.
    e. Change one line in a file under .claude/skills/ that came from the kit.
    Then run `scripts/verify.sh` and show VERIFY OK.

14. Prove the hook scripts work by running them by hand:
    - `echo '{"tool_input":{"file_path":"tools/labinfo/src/main.rs"}}' | scripts/agent-hooks/fmt.sh; tail -n 1 target/agent-hooks.log`
    - With throwaway change 13a in place: `echo '{}' | scripts/agent-hooks/stop-verify.sh; echo "exit=$?"` (expect exit=2 and the failure text). Undo 13a, run it again (expect exit=0), then `rm -f target/.stop-failures`.

15. Run `git add -A && git commit -m "Set up Rust workspace, checks, hooks and agent config"`. Don't push.

16. Reply with: the file tree (skip target/), the final verify output, the failure lines from step 13, the hook results from step 14, and anything you could not verify.
````
13. Read the restatement, then reply:
```text
go
```
14. When it's done, read its report. Every throwaway change in its step 13 must have produced a failure line.
15. Leave Claude Code.
```text
/exit
```
16. Push. The agent is blocked from pushing; you do it.
```bash
git push -u origin main
```
17. Watch CI go green.
```bash
gh run watch
```
18. Start Claude Code again so it loads the new hooks and AGENTS.md.
```bash
claude
```
    Check that AGENTS.md loaded. The answer should name `scripts/verify.sh` and `VERIFY OK`; if it doesn't, run `/config` and check **Project instructions**.
```text
Without reading any files, what does this repo's AGENTS.md say "done" means?
```
19. Test the hooks live.
```text
Add one blank line at the end of tools/labinfo/src/main.rs, then stop.
```
20. Check the log. Expect new `fmt` and `stop` lines with the current time.
```bash
tail -n 5 target/agent-hooks.log
```
21. Undo the test edit.
```bash
git checkout tools/labinfo/src/main.rs
```
22. Open `~/code/homelab` in **Grok Build** (formerly Cursor).
23. In Grok Build Settings, search "Third-Party". If **Include Third-Party Plugins, Skills, and Other Configs** exists, turn it on.
24. In the agent box, install pstack.
```text
/add-plugin pstack
```
25. Set pstack's models for Grok Build.
```text
/setup-pstack
```
26. Type `/` in the agent box and confirm that `rust-best-practices`, `rust-review` and `crate-notes` are listed.
27. Test the hooks in Grok Build.
```text
Add one blank line at the end of tools/labinfo/src/main.rs, then stop.
```
28. Check the log for new lines with the current time.
```bash
tail -n 5 target/agent-hooks.log
```
29. Only if no new lines appeared, add Grok Build's own hook file. (`.cursor/hooks.json` behaviour is UNVERIFIED.)
```bash
mkdir -p .cursor && cat > .cursor/hooks.json <<'EOF'
{
  "version": 1,
  "hooks": {
    "afterFileEdit": [ { "command": "./scripts/agent-hooks/fmt.sh cursor" } ],
    "stop": [ { "command": "./scripts/agent-hooks/stop-verify.sh cursor", "loop_limit": 3 } ]
  }
}
EOF
```
30. If you added that file, repeat steps 27–28.
31. Undo the test edit.
```bash
git checkout tools/labinfo/src/main.rs
```
32. In Grok Build, if superpowers is installed, turn it off in the plugin settings.
33. Make poteto-mode stick for the session: type `/poteto-mode`, then press **Option+Enter** (Mac) or **Alt+Enter** (Windows).
34. Back in Claude Code, generate the verification skill for your first binary. It lands in `.claude/skills/`, which both tools read.
```text
/pstack:create-verification-skill for tools/labinfo
```
35. Start your first real tool.
```text
/pstack:poteto-mode Build tools/pingcheck: read a TOML list of hosts and URLs, check each one, print an up/down table through homelab_core::output, and exit with code 1 if any are down. Restate this in your own words and propose 3 test cases before writing code.
```
36. When a concept in the diff is new to you, ask for an explanation (replace the concept).
```text
/pstack:teach ownership and borrowing in the code you just wrote
```
37. When you've corrected the same mistake twice, turn it into a check.
```text
/pstack:correct
```
38. At the end of a long session, keep what you learned as edits to your own skills.
```text
/pstack:reflect
```
39. After any kit PR merges, pull the new skills into homelab.
```bash
scripts/sync-kit.sh && git diff --stat .claude
```
40. Commit the sync.
```bash
git add .claude && git commit -m "Sync rust-agent-kit"
```
