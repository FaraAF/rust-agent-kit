"""python watch/test_watch.py"""
import json
import os

import watch

posts, issue = [], {}


def fake(url, data=None, method=None):
    if url.endswith("feed.xml"):
        return b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Other</title></entry><entry><title>Announcing Rust %s</title></entry></feed>' % rust
    if "crates.io" in url:
        if url.endswith("/tokio") and broken:
            raise OSError("down")
        return json.dumps({"crate": {"max_stable_version": "0.9.1" if url.endswith("/axum") else "1.44.0"}}).encode()
    if "/commits?" in url:
        return b'[{"sha": "abcdef1234567890"}]'
    if data is None:
        return json.dumps([issue] if issue else []).encode()
    posts.append((url.rsplit("/", 1)[-1], data))
    if "body" in data and "comments" not in url:
        issue.update(number=7, title=watch.TITLE, body=data["body"])
    return json.dumps(issue).encode()


def run():
    posts.clear()
    try:
        watch.main()
    except SystemExit as e:
        return str(e)


watch.fetch, rust, broken = fake, b"1.100.1", False
os.environ["GITHUB_REPOSITORY"] = "me/kit"
run()
assert posts[0][0] == "issues" and "**crate axum**: 0.8 → 0.9" in posts[1][1]["body"], posts
run()
assert posts == [], "a quiet week must write nothing"
rust = b"1.101.0"
run()
assert [p[0] for p in posts] == ["comments", "7"] and "1.100.1 → 1.101.0" in posts[0][1]["body"], posts
broken, rust = True, b"1.102.0"
assert "crate tokio: OSError" in run() and "1.102.0" in posts[0][1]["body"], "one dead source must not hide the others, and must fail loudly"
print("WATCH OK")
