---
name: crate-notes
description: Current versions and breaking changes for the Rust crates and toolchain used in my home-lab workspace, listed below. Use before adding a crate or writing code that calls one of them.
---
Your training data is older than these versions. Before writing code against a crate listed below, read its file.

Add crates with `cargo add <crate>`. Never type a version from memory.
Before you use an API you haven't seen in the project, read docs.rs for the version in the `Cargo.lock` of the project that uses the crate, not of this kit. If there isn't one, run `cargo generate-lockfile` in that project first.

## Files
- toolchain: [references/toolchain.md](references/toolchain.md)
- axum: [references/axum.md](references/axum.md)
- rand: [references/rand.md](references/rand.md)
- reqwest: [references/reqwest.md](references/reqwest.md)
- sqlx: [references/sqlx.md](references/sqlx.md)
