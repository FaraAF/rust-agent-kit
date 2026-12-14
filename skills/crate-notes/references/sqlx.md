# sqlx 0.9

## Use
- Needs Rust 1.94 or newer. Pick one runtime feature and one TLS feature separately. https://github.com/launchbadge/sqlx/blob/main/CHANGELOG.md
- For a first database, rusqlite 0.44 is simpler; use sqlx when you need async. https://crates.io/crates/rusqlite

## Breaking changes agents get wrong
- `query*()` takes `&str` → takes `impl SqlSafeStr`; SQL built with `format!` no longer compiles as before. Bind values instead. https://github.com/launchbadge/sqlx/blob/main/CHANGELOG.md
- Combined runtime+TLS features (e.g. `runtime-tokio-rustls`) → removed; use separate features. https://github.com/launchbadge/sqlx/blob/main/CHANGELOG.md

## Sources
- https://github.com/launchbadge/sqlx/blob/main/CHANGELOG.md
