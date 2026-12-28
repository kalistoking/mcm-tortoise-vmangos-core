#!/usr/bin/env python3
"""Gate on content logic in the core: every script, content event and content rule lives in a module.

The build fails when
  * src/scripts holds a file that is not part of the loader framework, or a framework file holds anything but the
    empty loader,
  * a source of the core registers a script (AddSC_, RegisterSpellScript, RegisterAuraScript, new Script, RegisterSelf),
  * a source of the core declares a script or world event class (anything derived from the bases in ROOTS, over any
    number of steps) that is not one of the framework classes in FRAMEWORK_CLASSES,
  * a source of the core names a creature, spell, item, object, area or place by id, name or coordinate, or tests a
    player class or a class spell family, and the line is not accepted in core_content_allow.tsv with a reason.

core_content_allow.tsv accepts lines per rule and file: their number and a digest of their text. Any change to them
fails the build until the entry is looked at again, so the list only changes on purpose. "--hits RULE FILE" prints the
lines and the two values.

What it cannot see: a rule that names its target through a variable or a table, and ids of one or two digits outside
comparisons.

  python core_content_gate.py [--root <core>] [--allow <tsv>] [--hits RULE FILE]
"""
import argparse
import hashlib
import io
import os
import re
import sys

SOURCE_DIRS = ("src/shared", "src/framework", "src/game", "src/mangosd", "src/realmd", "src/scripts")
RULE_DIRS = ("src/shared/", "src/framework/", "src/game/", "src/mangosd/")
SOURCE_SUFFIXES = (".h", ".hpp", ".cpp", ".cc", ".inl")

SCRIPTS_FRAMEWORK = frozenset((
    "CMakeLists.txt", "ScriptLoader.cpp", "ScriptLoader.h", "ScriptLoader_noscripts.cpp",
    "PrecompiledHeaders/scriptPCH.cpp", "PrecompiledHeaders/scriptPCH.h"))
LOADERS = ("src/scripts/ScriptLoader.cpp", "src/scripts/ScriptLoader_noscripts.cpp")
EMPTY_LOADER = re.compile(r"\A\s*void\s+AddScripts\s*\(\s*\)\s*\{\s*\}\s*\Z")

# a class derived from one of these, directly or through other classes, is a script or a content event
ROOTS = frozenset(("WorldEvent", "ScriptObject", "ScriptedAI", "ScriptedPetAI", "ScriptedInstance", "InstanceData",
                   "ZoneScript", "OutdoorPvP", "SpellScript", "AuraScript", "npc_escortAI", "FollowerAI"))
# the bases the modules build on, by name and the only file that may declare each
FRAMEWORK_CLASSES = {
    "Scripted_NoMovementAI": "src/game/AI/ScriptedAI.h",
    "npc_escortAI": "src/game/AI/ScriptedEscortAI.h",
    "FollowerAI": "src/game/AI/ScriptedFollowerAI.h",
    "ScriptedInstance": "src/game/AI/ScriptedInstance.h",
    "ScriptedInstance_PTR": "src/game/AI/ScriptedInstance.h",
    "InstanceData": "src/game/Maps/InstanceData.h",
    "OutdoorPvP": "src/game/Maps/ZoneScript.h",
}
# every ScriptObject type the core declares for modules is declared in this header
SCRIPT_OBJECT_HEADER = "src/game/ScriptObjects.h"

REGISTRATION = re.compile(
    r"\bAddSC_\w+|\bRegister(?:Spell|Aura)Script\s*\(|\bnew\s+Script\b|(?:->|\.)\s*RegisterSelf\s*\(")
# the core's own factories of the generic AIs and movement generators
FACTORY_FILE = "src/game/AI/CreatureAIRegistry.cpp"

CLASS_HEAD = re.compile(
    r"\b(?:class|struct)\s+"
    r"(?:(?:[A-Z][A-Z0-9_]*(?:_API|_EXPORT)|__declspec\s*\([^)]*\)|alignas\s*\([^)]*\)|\[\[[^\]]*\]\])\s+)*"
    r"([A-Za-z_]\w*)\s*(?:final\s*)?:(?!:)([^;{}()=]*)\{")
ALIAS = re.compile(r"\busing\s+(\w+)\s*=\s*(?:::)?([\w:]+)\s*;|\btypedef\s+(?:(?:class|struct)\s+)?([\w:]+)\s+(\w+)\s*;")

PLAYER_CLASS = r"(?:WARRIOR|PALADIN|HUNTER|ROGUE|PRIEST|SHAMAN|MAGE|WARLOCK|DRUID)\b"
NUMBER = r"(?:0x[0-9a-fA-F]{2,}|\d{2,})[uUlL]*"
# a content id behind a name; the two continents are the engine's own maps
NAMED_ID = r"(?:NPC|SPELL|ITEM|GO|QUEST|AREA|ZONE|BOSS)_\w+"
NAMED_MAP = r"MAP_(?!EASTERN_KINGDOMS\b|KALIMDOR\b)\w+"
# the arguments of a call, with casts up to two brackets deep
ARGUMENTS = r"(?:[^()]|\((?:[^()]|\([^()]*\))*\))*?"
RULES = {
    "id-compare": re.compile(
        r"(?:\b(?:\w*(?:[Ee]ntry|[Ss]pell_?[Ii][Dd]|[Aa]rea_?[Ii][Dd]|[Zz]one_?[Ii][Dd]|[Ii]tem_?[Ii][Dd]|[Qq]uest_?[Ii][Dd])"
        r"(?:\(\))?|Id|GetId\(\)|entry|zone|area|subzone|Category)\s*[!=]=\s*" + NUMBER + r"\b)|(?:\b" + NUMBER +
        r"\s*[!=]=\s*(?:\w+(?:->|\.))*\w*(?:[Ee]ntry|[Ss]pellId|[Aa]reaId|[Zz]oneId)(?:\(\))?(?!\w))"
        r"|(?:\b\w*(?:[Ee]ntry|[Ss]pell_?[Ii][Dd]|[Aa]rea_?[Ii][Dd]|[Zz]one_?[Ii][Dd]|[Ii]tem_?[Ii][Dd]|[Qq]uest_?[Ii][Dd])"
        r"(?:\(\))?|\bId|\bGetId\(\))\s*[!=]=\s*" + NAMED_ID +
        r"|\bGetMapId\(\)\s*[!=]=\s*(?:\d{2,}\b|" + NAMED_MAP + r")|\bcase\s+" + NAMED_MAP + r"\s*:"),
    "id-case": re.compile(r"\bcase\s+\d{3,}[uUlL]*\s*:"),
    "id-constant": re.compile(
        r"(?:\b(?:constexpr|const)\s+[\w:]+\s+|#\s*define\s+)(?:SPELL|NPC|ITEM|GO|QUEST|AREA|ZONE|FACTION|AURA|BOSS)_\w+"
        r"\s*=?\s*\(?\s*\d{3,}"),
    "id-list": re.compile(r"\{\s*\d{4,}[uU]?\s*(?:,\s*\d{4,}[uU]?\s*)+,?\s*\}"),
    "id-call": re.compile(
        r"\b(?:HasSpell|HasAura|CastSpell|CastCustomSpell|LearnSpell|AddSpell|RemoveSpell|RemoveAurasDueToSpell|GetSpellEntry|"
        r"AddItem|HasItemCount|GetQuestRewardStatus|GetQuestStatus|SummonCreature|SummonGameObject|FindNearestCreature|"
        r"FindNearestGameObject|PlayDirectSound|PlayDistanceSound)\s*\(" + ARGUMENTS + r"(?<![\w.])\d{3,}[uU]?(?![\w.])"),
    "name": re.compile(
        r"[Nn]ame\w*(?:\(\))?\s*[!=]=\s*\"[A-Z][^\"]*\"|\bstrn?i?cmp\w*\s*\([^;]*[Nn]ame[^;]*\"[A-Z][a-z]+"),
    "coordinate": re.compile(r"-?\b\d{2,}\.\d+f?\s*,\s*-?\d{2,}\.\d+f?"),
    "sql-id": re.compile(r"\"[^\"\n]*\b(?:entry|id|guid|map|zone|area)`?\s*(?:=|IN\s*\()\s*'?\d{2,}[^\"\n]*\""),
    "class": re.compile(
        r"[!=]=\s*CLASS_" + PLAYER_CLASS + r"|\bCLASS_" + PLAYER_CLASS + r"\s*[!=]=|\bcase\s+CLASS_" + PLAYER_CLASS +
        r"\s*:|\bCLASSMASK_WAND_USERS\b"),
    "family": re.compile(
        r"\bIsFitToFamily\w*\s*[<(]|SpellFamilyName\s*[!=]=\s*SPELLFAMILY_(?!GENERIC\b)|\bcase\s+SPELLFAMILY_(?!GENERIC\b)"
        r"|SpellFamilyFlags\s*(?:&|[!=]=)\s*(?:(?:U?I64LIT|U?INT64_C|uint64)\s*\(\s*)?(?:0x[0-9a-fA-F]+|[1-9]\d*)"
        r"|\bCF_(?:WARRIOR|PALADIN|HUNTER|ROGUE|PRIEST|SHAMAN|MAGE|WARLOCK|DRUID)_\w+"),
}
# the names of the family flag bits, a table of the client's data
FAMILY_BIT_NAMES = "src/game/Spells/SpellClassMask.h"

# comments, then the literals that may hold comment markers
TOKEN = re.compile(
    r'//(?:\\\r?\n|[^\n])*|/\*.*?\*/|\bR"([^ ()\\\t\r\n]{0,16})\(.*?\)\1"|"(?:\\.|[^"\\\n])*"|'
    r"(?<![0-9A-Za-z_])'(?:\\.|[^'\\\n])*'", re.S)


def strip_comments(text):
    """The source without comments; line numbers stay."""
    def replace(match):
        token = match.group(0)
        if token.startswith("/"):
            return "\n" * token.count("\n") or " "
        return token
    return TOKEN.sub(replace, text)


def walk(folder):
    for base, dirs, files in os.walk(folder):
        dirs.sort()
        for file_name in sorted(files):
            path = os.path.join(base, file_name)
            yield path, os.path.relpath(path, folder).replace(os.sep, "/")


def sources(root):
    """relative path -> source without comments"""
    result = {}
    for folder in SOURCE_DIRS:
        for path, relative in walk(os.path.join(root, *folder.split("/"))):
            if path.endswith(SOURCE_SUFFIXES):
                with io.open(path, encoding="utf-8-sig", errors="replace") as handle:
                    result["%s/%s" % (folder, relative)] = strip_comments(handle.read())
    return result


def simple_name(base):
    """"public virtual ::ns::Base<T>" -> "Base"."""
    base = re.sub(r"<.*", "", base, flags=re.S)
    words = [word for word in base.split() if word not in ("public", "protected", "private", "virtual")]
    return words[-1].split("::")[-1] if words else ""


def split_bases(text):
    parts, depth, current = [], 0, ""
    for char in text:
        depth += (char == "<") - (char == ">")
        if char == "," and depth <= 0:
            parts.append(current)
            current = ""
        else:
            current += char
    parts.append(current)
    return [name for name in (simple_name(part) for part in parts) if name]


def script_classes(files):
    """(path, name) of every class derived from a root, whatever the path through other classes and aliases."""
    declared, aliases = [], []
    for path, text in files.items():
        for match in CLASS_HEAD.finditer(text):
            declared.append((path, match.group(1), split_bases(match.group(2))))
        for match in ALIAS.finditer(text):
            name, target = (match.group(1), match.group(2)) if match.group(1) else (match.group(4), match.group(3))
            aliases.append((name, target.split("::")[-1]))
    derived = set(ROOTS)
    while True:
        more = {name for _, name, bases in declared if derived.intersection(bases)}
        more |= {name for name, target in aliases if target in derived}
        if more <= derived:
            break
        derived |= more
    return [(path, name) for path, name, bases in declared if derived.intersection(bases)]


def rule_hits(files):
    """(rule, path) -> the lines, whitespace normalized, in file order"""
    hits = {}
    for path, text in files.items():
        if not path.startswith(RULE_DIRS):
            continue
        for number, line in enumerate(text.split("\n"), 1):
            for rule, pattern in RULES.items():
                if rule == "family" and path == FAMILY_BIT_NAMES:
                    continue
                if pattern.search(line):
                    hits.setdefault((rule, path), []).append((number, " ".join(line.split())))
    return hits


def digest(lines):
    return hashlib.sha256("\n".join(sorted(text for _, text in lines)).encode("utf-8")).hexdigest()[:12]


def read_allow(path):
    """(rule, path) -> (count, digest, reason); malformed lines as failures"""
    allowed, failures = {}, []
    if not os.path.exists(path):
        return allowed, failures
    with io.open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            fields = line.split("\t")
            if len(fields) != 5 or not fields[2].isdigit() or not fields[4].strip():
                failures.append("core_content_allow.tsv:%d: want rule, file, count, digest, reason" % number)
                continue
            allowed[(fields[0], fields[1])] = (int(fields[2]), fields[3], fields[4])
    return allowed, failures


def check(root, allow=None):
    """(failures, accepted) as lines of text."""
    files = sources(root)
    failures, accepted = [], []

    for _, relative in walk(os.path.join(root, "src", "scripts")):
        if relative not in SCRIPTS_FRAMEWORK:
            failures.append("src/scripts/%s: content in the core" % relative)
    for path in LOADERS:
        if path in files and not EMPTY_LOADER.match(re.sub(r"(?m)^\s*#.*$", "", files[path])):
            failures.append("%s: the loader holds more than the empty AddScripts()" % path)
    for name, only_includes in (("scriptPCH.cpp", True), ("scriptPCH.h", False)):
        path = "src/scripts/PrecompiledHeaders/" + name
        if path in files:
            code = re.sub(r"(?m)^\s*#(?:[^\n]*\\\r?\n)*[^\n]*$", "", files[path])
            if (code.strip() if only_includes else "{" in code):
                failures.append("%s: code in the precompiled header" % path)

    for path, text in files.items():
        for number, line in enumerate(text.split("\n"), 1):
            found = REGISTRATION.search(line)
            if not found:
                continue
            if path == FACTORY_FILE and "RegisterSelf" in found.group(0) and "Factory<" in line:
                continue
            failures.append("%s:%d: the core registers a script (%s)" % (path, number, found.group(0).strip()))

    for path, name in script_classes(files):
        if FRAMEWORK_CLASSES.get(name) == path or path == SCRIPT_OBJECT_HEADER:
            continue
        failures.append("%s: script or event class %s in the core" % (path, name))

    allowed, bad = read_allow(allow or os.path.join(root, "tools", "mcm", "core_content_allow.tsv"))
    failures += bad
    hits = rule_hits(files)
    for key in sorted(set(hits) | set(allowed)):
        rule, path = key
        lines = hits.get(key, [])
        if key not in allowed:
            failures += ["%s:%d: content rule by %s: %s" % (path, number, rule, text) for number, text in lines]
            continue
        count, expected, reason = allowed[key]
        if len(lines) != count or digest(lines) != expected:
            failures.append("%s: the accepted %s lines changed (%d accepted, %d now): look at them (--hits %s %s)"
                            % (path, rule, count, len(lines), rule, path))
        else:
            accepted.append("%s: %d by %s: %s" % (path, count, rule, reason))

    return failures, accepted


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    parser.add_argument("--allow")
    parser.add_argument("--hits", nargs=2, metavar=("RULE", "FILE"))
    args = parser.parse_args()
    if not os.path.isdir(os.path.join(args.root, "src", "game")):
        print("core content gate: FAIL no src/game under %s" % args.root)
        return 1
    if args.hits:
        lines = rule_hits(sources(args.root)).get(tuple(args.hits), [])
        for number, text in lines:
            print("%s:%d: %s" % (args.hits[1], number, text))
        print("%s\t%s\t%d\t%s\t<reason>" % (args.hits[0], args.hits[1], len(lines), digest(lines)))
        return 0
    failures, accepted = check(args.root, args.allow)
    for line in failures:
        print("core content gate: FAIL %s" % line)
    print("core content gate: %d accepted entries, %d failures" % (len(accepted), len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
