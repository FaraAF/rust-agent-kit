# reqwest 0.13

## Use
- Add with `cargo add reqwest`; enable `json`, `query` or `form` features only when used. https://github.com/seanmonstar/reqwest/blob/master/CHANGELOG.md

## Breaking changes agents get wrong
- Default TLS: native-tls → rustls. https://github.com/seanmonstar/reqwest/blob/master/CHANGELOG.md
- Feature `rustls-tls` → `rustls`. https://github.com/seanmonstar/reqwest/blob/master/CHANGELOG.md
- `.query()` and `.form()` always available → need the `query` / `form` features. https://github.com/seanmonstar/reqwest/blob/master/CHANGELOG.md

## Sources
- https://github.com/seanmonstar/reqwest/blob/master/CHANGELOG.md
