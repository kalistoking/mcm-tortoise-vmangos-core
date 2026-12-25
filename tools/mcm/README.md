# tools/mcm

Helpers for the module (MCM) layer of the core. Most are one-off analysis scripts. Their usage is in each script's docstring.

## The export list of mangosd.exe (Windows)

`src/mangosd/mcm_exports.def` is the set of core symbols a dynamic module may import. `tools/mcm/gen_exports.py` generates it from the core's static libraries. Two reviewed files decide what is selected:

- `modules/mcm_export_classes.txt` lists classes. All members of a listed class are exported, plus its vtable and its `Singleton<T>` statics.
- `modules/mcm_export_symbols.txt` lists free functions and variables by name. A line `=<mangled> [DATA]` adds one exact symbol: a single member, a single overload, or a symbol `mangosd` defines itself.

Free functions named `Mcm*` are selected by their prefix. The exception is a helper that is `inline` in a `src/game/Mcm/*.h` header. A module compiles its own copy of such a helper. The core's library carries an out-of-line copy only when the optimizer chose not to inline one call. Selecting those copies would make the list depend on inlining decisions.

The list is **append-only**. The generator keeps every entry already in the committed `.def` (it reports them as "pinned") as long as every clean build still emits the symbol (below), even when the two lists above no longer select it. Before this rule, ~30 entries had been added to the `.def` by hand without a line in either list: PetAI/GuardAI/TotemAI/CritterAI members, the CreatureEventAI timers, the War Effort and talent helpers, a few stores. A plain regeneration silently dropped them, and the modules using them stopped linking.

Do not hand-edit the `.def`. To publish a new symbol, add a line to one of the two lists (an `=<mangled>` line for a single symbol), regenerate, and bump the API minor.

Regenerate from a Release build directory. The script runs `dumpbin` on all core libraries (the `CORE_LIBS` list) and on mangosd's own object files:

    python tools/mcm/gen_exports.py --classes modules/mcm_export_classes.txt --symbols modules/mcm_export_symbols.txt \
        --out src/mangosd/mcm_exports.def --build-dir <build> [--config Release] [-v]

Always pass the whole build directory, not a subset of libraries. A symbol missing from the given libraries counts as "gone". If a committed entry is gone (renamed or removed in the core), the run refuses to write and lists the entry. Look at it, then rerun with `--drop-gone`. A lambda instantiation (`<lambda_...>`) is the one exception: no module can import one, so it is never selected and drops by itself when its hash changes.

The list holds only what **every clean build emits**; anything else makes `mangosd` fail to link (LNK2001 on the `.def`) from an empty build directory while an old one still links. So:

- `modules.lib` is not read. It holds the static modules of that build directory, and they emit inline functions no core file emits.
- An inline function is never listed. A module does not import one: it compiles its own copy from the header. To export a function, define it in a `.cpp`.
- A template instantiation is listed only when a core `.cpp` instantiates the template explicitly (`template ...;`, `INSTANTIATE_*`).

A committed entry that breaks these rules is dropped by a regeneration and fails `--check`. Prove a changed list with a build from an empty build directory. Tests: `python tools/mcm/gen_exports_test.py`.

The output is sorted and comes out byte-identical when the libraries and lists are the same.

Check that the committed list covers what the built modules need. Run this after building the modules (it writes nothing):

    python tools/mcm/gen_exports.py --classes modules/mcm_export_classes.txt --symbols modules/mcm_export_symbols.txt \
        --out src/mangosd/mcm_exports.def --build-dir <build> --check

`--check` reads the undefined externals of every `modules/mod_*.dir/<config>/*.obj`. It fails, naming the module, when the core defines one of them and the `.def` lacks it. It works from object files, so it catches the gap even when the module's link already failed. It also fails on an entry that a clean build need not emit. It also lists the entries a regeneration would add.

## Parity gate

`python tools/mcm/parity_gate.py --reference <Tortoise checkout> [--listing] [--commits]` reports every Tortoise module,
module file, script and removal from the core that has no counterpart here, and fails on anything not reviewed into
`parity_gate_accept.tsv`. `module_drift.py` only compares the modules we already have. Run both at every Tortoise sync.
