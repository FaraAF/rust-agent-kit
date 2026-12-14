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
