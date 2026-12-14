# rand 0.10

## Use
- Add with `cargo add rand`; the API was renamed in 0.9 and again in 0.10, so older examples are wrong. https://github.com/rust-random/rand/blob/master/CHANGELOG.md

## Breaking changes agents get wrong
- `thread_rng()` → `rng()`. https://github.com/rust-random/rand/blob/master/CHANGELOG.md
- `gen()` → `random()`; `gen_range()` → `random_range()`. https://github.com/rust-random/rand/blob/master/CHANGELOG.md
- `rand::distributions` → `rand::distr`; `Standard` → `StandardUniform`. https://github.com/rust-random/rand/blob/master/CHANGELOG.md
- `Rng` (extension methods) → `RngExt`. https://github.com/rust-random/rand/blob/master/CHANGELOG.md
- `OsRng` → `SysRng`; `from_os_rng` removed; `make_rng()` added. https://github.com/rust-random/rand/blob/master/CHANGELOG.md
- `choose_multiple` → `sample`. https://github.com/rust-random/rand/blob/master/CHANGELOG.md

## Sources
- https://github.com/rust-random/rand/blob/master/CHANGELOG.md
