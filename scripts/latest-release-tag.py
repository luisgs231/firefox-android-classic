#!/usr/bin/env python3
"""Print the newest Firefox for Android release tag, e.g. FIREFOX-ANDROID_162_0_1_RELEASE."""
import re
import subprocess

out = subprocess.run(
    ["git", "ls-remote", "--tags", "--refs", "https://github.com/mozilla-firefox/firefox",
     "refs/tags/FIREFOX-ANDROID_*_RELEASE"],
    check=True, capture_output=True, text=True,
).stdout

tags = []
for line in out.splitlines():
    tag = line.rsplit("refs/tags/", 1)[-1]
    m = re.fullmatch(r"FIREFOX-ANDROID_(\d+)_(\d+)(?:_(\d+))?_RELEASE", tag)  # no betas
    if m:
        tags.append((tuple(int(x or 0) for x in m.groups()), tag))

if not tags:
    raise SystemExit("no Firefox for Android release tags found")
print(max(tags)[1])
