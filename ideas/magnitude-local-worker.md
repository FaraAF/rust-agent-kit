# Idea: local text worker for Claude Code

Status: not tested on my hardware. Source audit: Dec 19, 2026. Worth a one-PC trial. Two PCs deferred.

> **Audit note for Claude Code.** If I've asked you to audit this repo (or my repos), handle this file:
> 1. Say whether this idea has been tested or decided yet, going by the Status line above.
>    If it doesn't say tested, report "not checked yet on my hardware".
> 2. On my local PC, run Phase 1 and Phase 2 below (read only, no installs or downloads) to judge whether
>    it's worth doing on my hardware. If you can't reach my second PC, judge on this PC alone and say so.
> 3. If the verdict is "not worth it", ask me whether to delete this file, and delete it only after I say
>    yes. If it is worth it, add the one-line verdict to the Status line (no hardware details, this repo is public).

## The idea

Keep Claude in charge of planning and review. Give a local model one bounded text task at a time: summarize a public document, draft from supplied facts, or group synthetic log entries. Start with the smallest model that passes. Learning local inference is a separate goal from saving Claude usage.

## What's known

- [Magnitude](https://github.com/magnitudedev/magnitude) is [Apache-2.0](https://github.com/magnitudedev/magnitude/blob/main/LICENSE) with desktop, CLI and Docker options. Check the model's license separately. Check [hardware support](https://docs.magnitude.dev/hardware), not just the GPU brand: Metal on Apple silicon, CUDA on supported NVIDIA GPUs, Vulkan on supported GPUs, or CPU. Mac Docker is CPU-only.
- A supported sparse mixture-of-experts model can keep shared weights and frequently used experts in fast memory and stream others from RAM or SSD. For the GPU path, budget for active experts, shared weights, context cache and runtime buffers. CPU-only is a separate path. Prefer a model that fits in fast memory. No universal 3x ratio or 32-64 GB RAM requirement. Check the actual quantized file, free disk space and usable context. [Hardware guide](https://docs.magnitude.dev/hardware)
- The [vendor benchmarks](https://magnitude.dev/benchmarks) report prefill and decode, not end-to-end time to first token (TTFT). Independent examples: [AMD unified memory](https://seehiong.github.io/posts/2026/12/magnitude-vs-ollama-on-amd/), [RTX 5070](https://github.com/magnitudedev/magnitude/discussions/391), [RX 6800M](https://github.com/magnitudedev/magnitude/issues/421). These are not measurements of my PCs.
- Magnitude provides [OpenAI and Anthropic APIs](https://docs.magnitude.dev/api/endpoints). Its [Claude Code connection](https://docs.magnitude.dev/integrations/claude-code) changes gateway settings and can route hosted requests. [llama-server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) also serves Anthropic Messages. [Anthropic does not support non-Claude model routing](https://code.claude.com/docs/en/llm-gateway). Replacing the session model is not delegation.
- Preferred worker: leave Claude's login, model and base URL alone. Register one reviewed local [stdio MCP tool](https://code.claude.com/docs/en/mcp) with a fixed loopback destination. Give it only an operation and bounded sanitized text. POST to Magnitude at `http://127.0.0.1:10100/inference/v1/chat/completions` or llama-server at `http://127.0.0.1:8080/v1/chat/completions`. Return capped plain text. No filesystem, shell, arbitrary URLs, inherited cloud credentials, tool execution or automatic fallback. Treat results as untrusted. Claude can see tool inputs and outputs. This adapter is proposed, not installed.
- A remote HTTP client is not distributed inference. [llama.cpp RPC](https://github.com/ggml-org/llama.cpp/tree/master/tools/rpc) uses RPC-enabled builds, a remote RPC server (`ggml-rpc-server` in current docs; older builds call it `rpc-server`, so check yours) and coordinator `--rpc`. Default layer splitting increases capacity, not guaranteed speed. [exo](https://github.com/exo-explore/exo) also offers tensor parallelism. Check matching builds, OS and acceleration support first. Don't assume Linux GPU or native Windows support.

## How to assess it

This is a proposal, not permission to run commands, search private notes, change settings, install software, download models, publish results or delete this file. Start only when I ask. Stop at each checkpoint. Ask separately before installs, downloads, settings changes and network exposure.

### Phase 1: inventory, read only

On a home PC only, record OS, CPU, RAM available under normal load, GPU, free VRAM or unified memory, driver, SSD type and free space. If available, collect the second PC's inventory and wired link speeds. Don't require the second PC for the baseline. Keep inventories, paths, addresses, prompts and results in private lab notes. CHECKPOINT.

### Phase 2: decide on paper

Choose a small resident instruction model and one supported larger MoE only if useful. Record quantization, license, estimated memory at the target context, storage and actual backend support. Label estimates. Pick the first test and agree on acceptable latency and quality before downloading. CHECKPOINT.

### Phase 3: one PC

1. Prepare ten public or synthetic tasks with expected facts, omissions to avoid and an answer length limit. Run Claude alone as the control. Use a deterministic script for tasks that don't need a model.
2. Start the worker on loopback. Test raw inference before wiring in MCP. Record model ID, runtime version, quantization, context, reasoning, speculative decoding and cache settings. Use short and realistic long prompts. Separate first load from one cold request and at least five warm repeats per prompt size. Report median and range. Distinguish first nonempty token from first visible answer. Measure decode tok/s, full elapsed time, peak memory and disk activity.
3. With approval, try the MCP tool. Verify the local request hit the expected server and Claude remained the reviewer. Repeat the task set. Record accepted answers, missed facts, retries, Claude usage including review, human correction time and incremental wall power if measurable. Don't count subscription usage saved as cash saved.
4. Keep the smallest option meeting the agreed quality and latency goals. If delegation doesn't reduce Claude usage after review, call it a learning experiment, not a savings win. CHECKPOINT.

### Phase 4: optional capacity test

Proceed only if a named model improves useful output but does not fit or stalls on one PC, and the second PC adds enough fast memory. Prefer existing wired Ethernet. Measure actual throughput, round-trip latency and jitter. No hardware purchases for this test.

RPC is [experimental and insecure](https://github.com/ggml-org/llama.cpp/tree/master/tools/rpc). Use only non-sensitive lab hosts with an isolated direct link or dedicated lab VLAN and peer-only firewall rules. No shared household LAN access, internet exposure or port forwarding. Keep the HTTP API on loopback. If isolation isn't possible, skip this phase. Disable services and remove temporary rules afterward.

Compare one-node llama.cpp with two-node llama.cpp using the same model, quant, context, prompts and settings where feasible. Measure uncached transfer separately from warm inference. Compare the winner with the best single-PC worker on accepted task time and cost. If the model cannot run on one node, label this a capacity result, not a speedup. CHECKPOINT.
