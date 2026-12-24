#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Every module hook argument that McmHooks.h declares with a preset other than zero ("in: ...") is assigned
before the hook fires. McmHookInit zeroes the arguments, so a forgotten preset hands the core a zero.

A field comment that starts "stage N:" asks for the preset only where that stage is fired."""
import pathlib
import re
import sys

STRUCT = re.compile(r"struct (McmHook\w+) : McmHookArgs\s*\{(.*?)\n\};", re.S)
FIELD = re.compile(r"(\w+)\s*;\s*//\s*(.*)")
PRESET = re.compile(r"(?:^|\(|; |, )(?:stage (\d+): )?in: ([^;)]*)")
SITE = re.compile(r"\b(McmHook\w+)\s+(\w+)\s*(?:\{\})?;\s*McmHookInit\(\2,")


def presets(header):
    need = {}
    for struct in STRUCT.finditer(header):
        for name, comment in FIELD.findall(struct.group(2)):
            found = PRESET.search(comment)
            if found and not re.match(r"0\b", found.group(2).strip()):
                need.setdefault(struct.group(1), []).append((name, found.group(1)))
    return need


def check(root):
    need = presets((root / "src/game/Mcm/McmHooks.h").read_text(encoding="utf-8", errors="replace"))
    sites, missing = 0, []
    for path in sorted((root / "src").rglob("*.cpp")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for site in SITE.finditer(text):
            struct, var = site.groups()
            if struct not in need:
                continue
            sites += 1
            body = text[site.end():text.find("McmFireHook(%s)" % var, site.end())]
            stage = re.search(r"\b%s\.stage\s*=\s*(\d+)" % var, body)
            for name, only in need[struct]:
                if only is not None and stage and stage.group(1) != only:
                    continue
                if not re.search(r"\b%s\.%s\s*=[^=]" % (var, name), body):
                    line = text.count("\n", 0, site.start()) + 1
                    missing.append("%s:%d %s.%s is not preset" % (path.relative_to(root).as_posix(), line, struct, name))
    return sites, missing


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2])
    sites, missing = check(root)
    for line in missing:
        print(line)
    print("hook preset gate: %d fire sites with presets, %d missing" % (sites, len(missing)))
    return 1 if missing or not sites else 0


if __name__ == "__main__":
    sys.exit(main())
