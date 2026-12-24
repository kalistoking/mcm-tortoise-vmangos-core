#!/usr/bin/env python3
"""Gate: every Tortoise module and every Tortoise core removal has its counterpart here.

    python tools/mcm/parity_gate.py --reference PATH [--ref REF] [--root CORE] [--accept FILE]
                                    [--listing] [--commits] [--json]

module_drift.py compares the modules we have; it cannot show what we miss. This gate starts from the reference
(Tortoise) as it is at REF and from its history, and reports:

  module-missing  a reference module we do not have
  file-missing    a source file of a reference module that our module of that name lacks
  script-missing  a script name a reference module registers that no module of ours registers
  script-moved    ... that a different module of ours registers
  core-file       a file the reference removed from src/ that our src/ still has
  core-script     a script our src/ registers that the reference removed from src/ or registers in a module
  core-line       a line with an id that a leaves-the-core commit removed from src/ and our src/ still has
  stale-accept    an accept entry that matches nothing any more

A leaves-the-core commit is any commit that removes lines under src/ and adds lines under modules/; subjects are
not read. Everything is judged against the reference at REF, so a removal the reference took back is not reported.
core-line sees only removed lines that carry a number of three or more digits or an id constant: a commit without
such a line, script or file is counted as "not checkable" (--commits lists them) and needs a look by hand.
Module SQL is not compared (our data lives in the database repository).

--listing adds what exists only here (modules, module files, scripts, core script files); it never fails the gate.
--accept (default tools/mcm/parity_gate_accept.tsv): kind<TAB>key<TAB>reason, key may be a glob; reviewed
entries only. Without --ref (or $MCM_REFERENCE_REF) the newest of HEAD and every */1181dev of the reference
checkout is used; nothing is fetched.

Exit: 0 nothing unaccepted, 1 findings, 2 tool error.
"""
import argparse
import fnmatch
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from module_drift import ToolError, git, ref_name, unify_name  # noqa: E402

SRC_EXT = ('.cpp', '.h')
# a script registration: s->Name = "x"; or Register*Script("x", ...)
NAME = re.compile(r'\b\w+\s*->\s*Name\s*=\s*"([^"]+)"\s*;|\bRegister(?:Spell|Aura|SpellAndAura)Script\s*\(\s*"([^"]+)"')
SPECIFIC = re.compile(r'(?<![\w.])\d{3,}(?![\w.])|\b(?:SPELL|NPC|GO|ITEM|QUEST|MAP|ZONE|AREA)_[A-Z0-9_]+\b')


def norm(line):
    return ' '.join(line.split())


def strip_comment(line):
    return norm(re.sub(r'//.*|/\*.*?\*/', '', line))


def names_in(text):
    return {a or b for a, b in NAME.findall(text)}


def module_key(name):
    return name.replace('mod-wboss-', 'mod-event-', 1)


class Tree:
    """src/ and modules/ source of one side: {path: text}."""

    def __init__(self, files):
        self.core, self.modules = {}, {}
        for path, text in files.items():
            if path.startswith('src/'):
                self.core[path] = text
            else:
                parts = path.split('/')
                if len(parts) > 2:
                    self.modules.setdefault(module_key(parts[1]), {})[path] = text
        self.core_names = {}
        self.core_base = {}
        for path, text in sorted(self.core.items()):
            self.core_base.setdefault(os.path.basename(path), []).append(path)
            for name in names_in(text):
                self.core_names.setdefault(name, path)
        self.module_names = {}
        for module, files_ in sorted(self.modules.items()):
            for path, text in files_.items():
                for name in names_in(text):
                    self.module_names.setdefault(name, set()).add(module)


def read_ref(repo, ref):
    """All source under src/ and modules/ at ref, in one git call."""
    import subprocess
    listing = [p for p in git(repo, 'ls-tree', '-r', '--name-only', ref, '--', 'src', 'modules').split('\n')
               if p.endswith(SRC_EXT)]
    proc = subprocess.run(['git', '-C', repo, 'cat-file', '--batch'], capture_output=True,
                          input=''.join('%s:%s\n' % (ref, p) for p in listing).encode('utf8'))
    if proc.returncode:
        raise ToolError('git cat-file failed')
    files, data, at = {}, proc.stdout, 0
    for path in listing:
        end = data.index(b'\n', at)
        size = int(data[at:end].split()[-1])
        files[path] = data[end + 1:end + 1 + size].decode('utf8', 'replace')
        at = end + 2 + size
    return files


def read_dir(root):
    files = {}
    for top in ('src', 'modules'):
        for base, _, names in os.walk(os.path.join(root, top)):
            for name in names:
                if name.endswith(SRC_EXT):
                    path = os.path.join(base, name)
                    with open(path, encoding='utf8', errors='replace') as handle:
                        files[os.path.relpath(path, root).replace(os.sep, '/')] = handle.read()
    return files


def newest_ref(repo):
    refs = ['HEAD'] + [r for r in git(repo, 'for-each-ref', '--format=%(refname)', 'refs').split('\n')
                       if r.endswith('/1181dev')]
    return max(refs, key=lambda r: int(git(repo, 'log', '-1', '--format=%ct', r)))


def history(repo, ref):
    """Commits since modules/ appeared: id, subject, removed src lines, deleted src paths, leaves flag."""
    first = git(repo, 'log', '--reverse', '--format=%H', ref, '--', 'modules/').split('\n')[0]
    if not first:
        raise ToolError('no commit under modules/ at %s' % ref)
    log = git(repo, 'log', '--no-merges', '--reverse', '-M', '-p', '--format=%x01%h%x02%s', ref,
              '--not', first + '^@', '--', 'src', 'modules')
    commits = []
    for block in log.split('\x01')[1:]:
        head, _, body = block.partition('\n')
        sha, subject = head.split('\x02', 1)
        removed, added, gone, adds_module = {}, set(), set(), False
        old = new = None
        in_hunk = False
        for line in body.split('\n'):
            if line.startswith('diff --git '):
                in_hunk = False
                match = re.match(r'diff --git a/(.*) b/(.*)$', line)
                old, new = match.groups() if match else (None, None)
            elif not in_hunk and line.startswith(('deleted file', 'rename from ')):
                if old and old.startswith('src/') and old.endswith(SRC_EXT):
                    gone.add(old)
            elif line.startswith('@@'):
                in_hunk = True
            elif in_hunk and line[:1] == '-' and old and old.startswith('src/') and old.endswith(SRC_EXT):
                removed.setdefault(old, []).append(line[1:])
            elif in_hunk and line[:1] == '+':
                if new and new.startswith('src/'):
                    added.add(strip_comment(line[1:]))
                elif new and new.startswith('modules/'):
                    adds_module = True
        # A pure rename into modules/ has no added line.
        adds_module = adds_module or bool(re.search(r'^rename to modules/', body, re.M))
        leaves = adds_module and bool(removed or gone)
        commits.append({'sha': sha, 'subject': subject, 'removed': removed, 'added': added, 'gone': gone,
                        'leaves': leaves})
    return commits


def compare(ref, ours, commits):
    """(findings, per leaves-the-core commit ledger, listing of what exists only here)."""
    found = {}

    def add(kind, key, detail='', commit=''):
        item = found.setdefault((kind, key), {'kind': kind, 'key': key, 'detail': detail, 'commits': []})
        if commit and commit not in item['commits']:
            item['commits'].append(commit)

    our_literals = set()
    for files in ours.modules.values():
        for text in files.values():
            our_literals.update(re.findall(r'"([A-Za-z0-9_]+)"', text))

    for module, files in sorted(ref.modules.items()):
        if module not in ours.modules:
            add('module-missing', module, '%d source file(s)' % len(files))
            continue
        have = {unify_name(os.path.basename(p)) for p in ours.modules[module]}
        for path in sorted(files):
            if unify_name(os.path.basename(path)) not in have:
                add('file-missing', '%s/%s' % (module, os.path.basename(path)))
    for name, modules in sorted(ref.module_names.items()):
        here = ours.module_names.get(name, set())
        if modules & here:
            continue
        if here:
            add('script-moved', name, 'reference %s, ours %s' % (', '.join(sorted(modules)), ', '.join(sorted(here))))
        elif name not in our_literals:
            add('script-missing', name, 'reference %s' % ', '.join(sorted(modules)))

    for name, path in sorted(ours.core_names.items()):
        if name in ref.module_names and name not in ref.core_names:
            add('core-script', name, '%s; reference has it in %s' % (path, ', '.join(sorted(ref.module_names[name]))))

    ref_core_lines = {}

    def still_in_ref(base, line):
        if base not in ref_core_lines:
            ref_core_lines[base] = {strip_comment(x) for p in ref.core_base.get(base, ())
                                    for x in ref.core[p].split('\n')}
        return line in ref_core_lines[base]

    our_core_lines = {}

    def ours_with(base, line):
        if base not in our_core_lines:
            our_core_lines[base] = {p: {strip_comment(x) for x in ours.core[p].split('\n')}
                                    for p in ours.core_base.get(base, ())}
        return [p for p, lines in our_core_lines[base].items() if line in lines]

    ever_gone = set()
    ledger = []
    for commit in commits:
        sha, checkable, keys = commit['sha'], False, set()
        for path in sorted(commit['gone']):
            base = os.path.basename(path)
            ever_gone.add(base)
            checkable = True
            if base not in ref.core_base:
                for mine in ours.core_base.get(base, ()):
                    add('core-file', mine, commit['subject'], sha)
                    keys.add(('core-file', mine))
        for path, lines in sorted(commit['removed'].items()):
            base = os.path.basename(path)
            for name in sorted(names_in('\n'.join(lines))):
                checkable = True
                if name in ours.core_names and name not in ref.core_names:
                    add('core-script', name, ours.core_names[name], sha)
                    keys.add(('core-script', name))
            if not commit['leaves'] or path in commit['gone']:
                continue
            for line in lines:
                line = strip_comment(line)
                if len(line) < 12 or line.startswith(('#include', '*', '/*')) or not SPECIFIC.search(line) \
                        or line in commit['added']:
                    continue
                checkable = True
                if still_in_ref(base, line):
                    continue
                for mine in ours_with(base, line):
                    key = '%s: %s' % (mine, line)
                    add('core-line', key, commit['subject'], sha)
                    keys.add(('core-line', key))
        if commit['leaves']:
            ledger.append({'sha': sha, 'subject': commit['subject'], 'checkable': checkable, 'keys': keys})

    # A line of a file that is reported as a whole is not reported again: its commit goes to the file's entry.
    for kind, key in [k for k in found if k[0] == 'core-line']:
        path = key.split(': ', 1)[0]
        if ('core-file', path) in found:
            for sha in found.pop((kind, key))['commits']:
                add('core-file', path, commit=sha)
            for row in ledger:
                if (kind, key) in row['keys']:
                    row['keys'] = (row['keys'] - {(kind, key)}) | {('core-file', path)}

    everywhere = set(ref.core_names) | set(ref.module_names)
    listing = {
        'vmangos-module': sorted(set(ours.modules) - set(ref.modules)),
        'vmangos-module-file': sorted(
            '%s/%s' % (m, os.path.basename(p)) for m, files in ours.modules.items() if m in ref.modules
            for p in files if unify_name(os.path.basename(p))
            not in {unify_name(os.path.basename(x)) for x in ref.modules[m]}),
        'vmangos-script': sorted((set(ours.core_names) | {n for n, ms in ours.module_names.items()
                                                          if ms & set(ref.modules)}) - everywhere),
        'vmangos-core-script-file': sorted(
            p for p in ours.core if p.startswith('src/scripts/') and os.path.basename(p) not in ref.core_base
            and os.path.basename(p) not in ever_gone),
    }
    return [found[k] for k in sorted(found)], ledger, listing


def load_accept(path):
    entries = []
    if path and os.path.isfile(path):
        with open(path, encoding='utf8') as handle:
            for line in handle:
                if line.strip() and not line.startswith('#'):
                    fields = line.rstrip('\r\n').split('\t')
                    if len(fields) != 3 or not fields[2].strip():
                        raise ToolError('accept list line needs kind, key, reason: %r' % line)
                    entries.append(tuple(fields))
    return entries


def apply_accept(findings, entries):
    used, left, accepted = set(), [], []
    for item in findings:
        hits = [e for e in entries if e[0] == item['kind']
                and (e[1] == item['key'] or fnmatch.fnmatchcase(item['key'], e[1]))]
        used.update(hits)
        (accepted if hits else left).append(item)
    for entry in entries:
        if entry not in used:
            left.append({'kind': 'stale-accept', 'key': '%s %s' % entry[:2], 'detail': entry[2], 'commits': []})
    return left, accepted


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--reference', default=os.environ.get('MCM_REFERENCE_REPO', ''))
    ap.add_argument('--ref', default=os.environ.get('MCM_REFERENCE_REF', ''))
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(HERE)))
    ap.add_argument('--accept', default=os.path.join(HERE, 'parity_gate_accept.tsv'))
    ap.add_argument('--listing', action='store_true')
    ap.add_argument('--commits', action='store_true')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    try:
        if not a.reference:
            raise ToolError('give --reference or set MCM_REFERENCE_REPO')
        ref_at = a.ref or newest_ref(a.reference)
        ref = Tree(read_ref(a.reference, ref_at))
        if not ref.modules:
            raise ToolError('no modules/ source at %s in %s' % (ref_at, a.reference))
        ours = Tree(read_dir(a.root))
        if not ours.core or not ours.modules:
            raise ToolError('no src/ or modules/ under %s' % a.root)
        findings, ledger, listing = compare(ref, ours, history(a.reference, ref_at))
        findings, accepted = apply_accept(findings, load_accept(a.accept))
        sha = git(a.reference, 'rev-parse', '--short', ref_at).strip()
    except (ToolError, OSError) as e:
        print('parity_gate: error: %s' % e, file=sys.stderr)
        return 2
    open_keys = {(f['kind'], f['key']) for f in findings}
    for row in ledger:
        row['open'] = len(row['keys'] & open_keys)
        del row['keys']
    count = {}
    for item in findings:
        count[item['kind']] = count.get(item['kind'], 0) + 1
    summary = {
        'reference': '%s %s' % (ref_at, sha), 'findings': count, 'accepted': len(accepted),
        'leaves-the-core commits': len(ledger), 'with removals still here': sum(1 for r in ledger if r['open']),
        'not checkable': sum(1 for r in ledger if not r['checkable']),
        'only here': {k: len(v) for k, v in listing.items()},
    }
    if a.json:
        print(json.dumps({'summary': summary, 'findings': findings, 'commits': ledger, 'listing': listing},
                         indent=1))
        return 1 if findings else 0
    for item in findings:
        print('%-14s %s%s%s' % (item['kind'], item['key'], '  [%s]' % item['detail'] if item['detail'] else '',
                                '  <%s>' % ' '.join(item['commits']) if item['commits'] else ''))
    if a.commits:
        print('\nleaves-the-core commits:')
        for row in ledger:
            state = '%d open' % row['open'] if row['open'] else ('ok' if row['checkable'] else 'not checkable')
            print('  %s %-13s %s' % (row['sha'], state, row['subject']))
    if a.listing:
        for kind, keys in sorted(listing.items()):
            print('\n%s (%d):' % (kind, len(keys)))
            for key in keys:
                print('  %s' % key)
    print('\n' + json.dumps(summary, indent=1))
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
