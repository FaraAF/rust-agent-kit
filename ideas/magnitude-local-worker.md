# Idea: local worker model for Claude Code (Magnitude, maybe two PCs)

Status: not tested. Added Dec 2026.

> **Audit note for Claude Code.** If you are auditing this repo (or my repos), handle this file:
> 1. Say whether this idea has been tested or decided yet. Look for results in my
>    private homelab notes and in this file's Status line. If you find nothing, say "not checked yet".
> 2. On my local PC, run Phase 1 and Phase 2 below (read only, no installs) to judge
>    whether it's worth doing on my hardware. If I'm away and you can't get my second
>    PC's details, judge on this PC alone and say so.
> 3. If the verdict is "not worth it", ask me whether to delete this file, and delete
>    it only after I say yes. If it is worth it, set Status to "assessed" with the
>    one-line verdict (no hardware details, this repo is public).

## The idea

Run a big open model at home and hand it simple, low-risk subtasks
(summaries, first drafts, log triage). Claude keeps planning and review.
Goal: lower Claude usage and learn local inference as a home lab project.

Two ways to get a big enough model:

1. **One PC with Magnitude.** Magnitude splits a model across GPU memory, RAM and SSD.
2. **Two PCs together.** Split one model across both machines over the home network.

## What's known (checked Dec 2026)

- Magnitude is free and open source (Apache 2.0), for macOS, Windows and Linux,
  on NVIDIA, AMD, Intel, Apple or CPU only. It has a desktop app, a CLI and Docker.
- It works best with mixture-of-experts models. The GPU must hold at least the active experts.
- "3x bigger than your GPU" still needs lots of RAM (32 to 64 GB) and a fast NVMe SSD.
- Its speed numbers come from the maker's own tests and leave out time to first token.
- It offers an OpenAI-compatible API. Its README lists Claude Code as "one click",
  with no steps. Claude Code talks the Anthropic Messages API, so this needs a real test.
- Magnitude's README says nothing about running across several machines.
- Splitting one model across two PCs is done today with llama.cpp RPC
  (`rpc-server` on one PC, `--rpc` on the other) or exo. Both put different layers
  on each machine, so the PCs take turns: it fits a bigger model, it is not faster.
  Use wired Ethernet (2.5 GbE is better than 1 GbE), never Wi-Fi between them.
  llama.cpp RPC has no login or encryption, so keep it on the home network only.

Sources:
- https://github.com/magnitudedev/magnitude
- https://www.youtube.com/shorts/CO41BxWBSWM
- https://localaimaster.com/blog/distributed-inference-local-ai

## For Claude Code: assess this, then try it

You are on one of my home PCs. Work in phases. Stop at each **CHECKPOINT** and ask me
before going on. Ask before you install anything or download a model.

**Phase 1: inventory (read only).**
For this PC, list: OS, CPU, RAM, GPU and its memory, free NVMe space, network link speed
(wired or Wi-Fi). Give me the commands to get the same list from my second PC, and
I'll paste the result back.

**Phase 2: verdict on paper.**
Using both inventories, answer in a short table:
- Which open models fit on the best single PC with Magnitude, and a guess at speed.
- Whether joining both PCs (llama.cpp RPC or exo) fits a meaningfully bigger or better
  model, or whether one PC is enough.
- Whether my network between them is good enough.
- Whether Claude Code (or another agent such as OpenCode) can use the result as a worker,
  and how: direct, through an Anthropic-compatible endpoint, a proxy, or an MCP tool.
Say plainly if it isn't worth doing on my hardware. **CHECKPOINT.**

**Phase 3: smallest real test (only if Phase 2 says yes).**
Install Magnitude (or llama.cpp) on one PC, run one recommended model, and measure
time to first token and tokens per second on a real prompt. Then try one simple
delegated task from Claude Code. **CHECKPOINT.**

**Phase 4: two PCs (only if Phase 2 says it's worth it).**
Set up the split on the home network only, measure the same numbers, and compare
with Phase 3.

**Rules**
- This repo is public. Put hardware details, addresses and results in my private
  homelab notes, never in this repo.
- Never expose a model server or RPC port to the internet.
- Verify numbers by running them; don't quote the maker's benchmarks as results.
