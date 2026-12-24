#!/usr/bin/env python3
"""Gate on content logic in the core: every script and every content event lives in a module.

The build fails when
  * src/scripts holds a file that is not part of the loader framework,
  * the core's script loader calls a script,
  * a header or source of src/game declares a world event class (derived from WorldEvent).

PENDING lists what has not moved yet. It is printed on every build and only ever gets shorter: delete an entry
together with what it names.

  python core_content_gate.py [--root <core>]
"""
import argparse
import io
import os
import re
import sys

FRAMEWORK = re.compile(r"^(CMakeLists\.txt|ScriptLoader\.(cpp|h)|ScriptLoader_noscripts\.cpp|PrecompiledHeaders/.+)$")
EVENT_CLASS = re.compile(r"\b(?:struct|class)\s+(\w+)(?:\s+final)?\s*:\s*(?:public\s+)?WorldEvent\b")
LOADER_CALL = re.compile(r"\bAddSC_\w+")

PENDING = {
    "files": (),
    "calls": (),
    "events": (),
}


def read(path):
    """The source without comments."""
    with io.open(path, encoding="utf-8", errors="replace") as handle:
        return re.sub(r"/\*.*?\*/|//[^\n]*", " ", handle.read(), flags=re.S)


def walk(folder):
    for base, _, files in os.walk(folder):
        for file_name in sorted(files):
            path = os.path.join(base, file_name)
            yield path, os.path.relpath(path, folder).replace(os.sep, "/")


def check(root):
    """(failures, pending) as lines of text."""
    failures, pending = [], []

    def sort_out(found, allowed, text):
        (pending if found in allowed else failures).append(text)

    scripts = os.path.join(root, "src", "scripts")
    for _, relative in walk(scripts):
        if not FRAMEWORK.match(relative):
            sort_out(relative, PENDING["files"], "src/scripts/%s: content in the core" % relative)

    loader = os.path.join(scripts, "ScriptLoader.cpp")
    for call in sorted(set(LOADER_CALL.findall(read(loader)))):
        sort_out(call, PENDING["calls"], "src/scripts/ScriptLoader.cpp: the core calls %s" % call)

    for path, relative in walk(os.path.join(root, "src", "game")):
        if path.endswith((".h", ".cpp")):
            for name in EVENT_CLASS.findall(read(path)):
                sort_out(name, PENDING["events"], "src/game/%s: event class %s in the core" % (relative, name))

    return failures, pending


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    failures, pending = check(parser.parse_args().root)
    for line in pending:
        print("core content gate: pending %s" % line)
    for line in failures:
        print("core content gate: FAIL %s" % line)
    print("core content gate: %d pending, %d failures" % (len(pending), len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
