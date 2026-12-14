# axum 0.8

## Use
- Add with `cargo add axum`; pair with tokio and tower-http 0.7. https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md
- Add a startup smoke test that builds the Router: bad route syntax compiles but panics at startup. https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md

## Breaking changes agents get wrong
- Path params: `/:id` → `/{id}`; wildcards: `/*rest` → `/{*rest}` (old syntax panics at startup). https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md
- Handlers and state must be `Sync`. https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md
- `Host` extractor → moved to `axum-extra`. https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md
- `Option<Path<T>>` no longer silently swallows extraction errors. https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md

## Sources
- https://github.com/tokio-rs/axum/blob/main/axum/CHANGELOG.md
