#!/usr/bin/env python3
"""Put the Firefox 147 (pre-Nova) colors back into a Firefox for Android source tree.

Usage: apply_classic_look.py <path-to-firefox-source>

Exits with an error if the code it expects is gone, so a changed Firefox
never gets published with a half-applied look.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEME_FUNCS = ["acornDarkColorScheme", "acornLightColorScheme", "acornPrivateColorScheme"]
ACORN_COLORS = ("mobile/android/android-components/components/compose/base/src/main/java/"
                "mozilla/components/compose/base/theme/AcornColors.kt")
PHOTON_XML = "mobile/android/android-components/components/ui/colors/src/main/res/values/photon_colors.xml"
FENIX_RES = "mobile/android/fenix/app/src/main/res/"
# Firefox 162 still has 117 / 57 of the 147 color names. Fail if fewer than
# half of those remain: Mozilla then renamed them and the patch needs updating.
MIN_SHARED = {"values/colors.xml": 58, "values-night/colors.xml": 28}


def fail(msg):
    sys.exit(f"apply_classic_look: ERROR: {msg}")


def find_function(src, name):
    """Return (start, end) of `fun name(): ColorScheme = <call>(...)<optional .copy(...)>`."""
    m = re.search(rf"^fun {name}\(\): ColorScheme\s*=", src, re.M)
    if not m:
        fail(f"{name} not found in AcornColors.kt")
    i = src.index("(", m.end())
    depth = 0
    for j in range(i, len(src)):
        if src[j] == "(":
            depth += 1
        elif src[j] == ")":
            depth -= 1
            if depth == 0:
                return m.start(), j + 1
    fail(f"could not find the end of {name}")


def split_functions(text):
    parts = {}
    for name in SCHEME_FUNCS:
        s, e = find_function(text, name)
        parts[name] = text[s:e]
    return parts


def patch_compose(root):
    path = root / ACORN_COLORS
    if not path.exists():
        fail(f"{ACORN_COLORS} is missing")
    src = path.read_text()
    old = split_functions((HERE / "color-schemes-147.kt").read_text())
    for name in SCHEME_FUNCS:
        s, e = find_function(src, name)
        src = src[:s] + old[name] + src[e:]
    for imp in ["mozilla.components.ui.colors.PhotonColors", "androidx.compose.ui.graphics.Color",
                "androidx.compose.material3.darkColorScheme", "androidx.compose.material3.lightColorScheme"]:
        if f"import {imp}\n" not in src:
            src = re.sub(r"^(package [^\n]+\n)", rf"\1\nimport {imp}\n", src, count=1, flags=re.M)
    path.write_text(src)
    print(f"compose: restored {', '.join(SCHEME_FUNCS)}")


def resolve(value, rel, snapshot):
    """Follow 147 references like @color/fx_mobile_text_color_primary to their final value."""
    for _ in range(20):
        m = re.fullmatch(r"@color/(\w+)", value)
        if not m or m.group(1).startswith("photon"):
            return value
        name = m.group(1)
        nxt = snapshot[rel].get(name) or snapshot["values/colors.xml"].get(name)
        if nxt is None:
            return value
        value = nxt
    return value


def usable(value, photon):
    """Only values that exist in the new Firefox: hex colors, Android colors, Photon colors."""
    if re.fullmatch(r"#[0-9A-Fa-f]{3,8}|@android:color/\w+", value):
        return True
    m = re.fullmatch(r"@color/(photon\w+)", value)
    return bool(m) and m.group(1) in photon


def patch_xml(root):
    photon = set(re.findall(r'name="(photon\w+)"', (root / PHOTON_XML).read_text()))
    snapshot = json.loads((HERE / "colors-147.json").read_text())
    for rel, old_colors in snapshot.items():
        path = root / FENIX_RES / rel
        if not path.exists():
            fail(f"{FENIX_RES}{rel} is missing")
        text = path.read_text()
        shared = changed = 0
        for name, value in old_colors.items():
            pat = re.compile(rf'(<color name="{re.escape(name)}"[^>]*>)([^<]*)(</color>)')
            m = pat.search(text)
            if not m:
                continue
            shared += 1
            value = resolve(value, rel, snapshot)
            if not usable(value, photon):
                continue  # no 147 value that still exists, keep the new one
            if m.group(2).strip() != value:
                text = text[:m.start(2)] + value + text[m.end(2):]
                changed += 1
        if shared < MIN_SHARED.get(rel, 1):
            fail(f"{rel}: only {shared} of {len(old_colors)} old color names still exist")
        path.write_text(text)
        print(f"xml {rel}: {changed} colors set back ({shared} names shared with 147)")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    patch_compose(root)
    patch_xml(root)


if __name__ == "__main__":
    main()
