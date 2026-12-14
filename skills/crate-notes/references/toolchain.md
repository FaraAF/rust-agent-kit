# toolchain 1.100.1

## Use
- Rust 1.100.1 is the current stable (27 Nov 2026); pin it exactly in rust-toolchain.toml. https://blog.rust-lang.org/releases
- Edition 2024 for all crates; resolver = "3" in the workspace. https://blog.rust-lang.org/2026/11/12/Rust-1.100.0/
- Cargo warns on unused dependencies via the `unused_dependencies` lint under `[lints.cargo]`; build with `--all-targets` so it sees test-only deps. https://blog.rust-lang.org/2026/11/12/Rust-1.100.0/
- `[registry] global-min-publish-age = "3 days"` in .cargo/config.toml makes `cargo update` skip brand-new crate versions. https://blog.rust-lang.org/2026/11/12/Rust-1.100.0/

## Breaking changes agents get wrong
- The never type `!` is stable and `Infallible` is now an alias for it; don't add workarounds for unstable `!`. https://blog.rust-lang.org/2026/11/12/Rust-1.100.0/

## Sources
- https://blog.rust-lang.org/2026/11/12/Rust-1.100.0/
- https://blog.rust-lang.org/releases
