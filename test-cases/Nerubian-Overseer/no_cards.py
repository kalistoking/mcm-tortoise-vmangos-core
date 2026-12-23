import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Nerubian-Overseer/no_cards.py"
CHECK_ONLY = "--check" in sys.argv
DIRTY = []


def jstr(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif o < 0x20 or o == 0x7F:
            out.append("\\u%04x" % o)
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def tv(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return ("%g" % v) if v != int(v) else str(int(v))
    if isinstance(v, str):
        return jstr(v)
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(tv(x) for x in v) + "]"
    if isinstance(v, dict):
        if not v:
            return "{}"
        return "{ " + ", ".join("%s = %s" % (k, tv(x)) for k, x in v.items()) + " }"
    raise TypeError(repr(v))


CHECK_ORDER = ["expect", "forbid", "any", "without", "eyes", "forbid_err", "log", "anchor_on", "anchor_log", "after",
               "anchor_plus", "within", "before", "min", "max", "premise", "literal", "per_unit", "per_caster", "when", "when_log", "latest", "quote"]


def ordered(d):
    keys = [k for k in CHECK_ORDER if k in d] + [k for k in d if k not in CHECK_ORDER]
    return {k: d[k] for k in keys}



def A(d, c=None):
    return (d, c)


def say(t, c=None):
    return A({"say": t}, c)


def w(n, c=None):
    return A({"wait": n}, c)


def lua(code, c=None):
    return A({"lua": code}, c)


def mark(n, c=None):
    return A({"mark": n}, c)


def wait_for(log, text, within, after=None, c=None):
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    return A({"wait_for": d}, c)


def until(code, every=1, mx=10, mk=None, sayc=None, c=None, face=False):
    d = {"until": code}
    if sayc:
        d["say"] = sayc
    d["every"] = every
    d["max"] = mx
    if mk:
        d["mark"] = mk
    if face:
        d["face"] = True
    return A(d, c)



def esc(name):
    """A unit name inside a Lua '...' literal. The runner's slot renamer turns every whole-word One / Two / Three of a card string
    into the slot's name, so "Elder 'One Eye'" would become "Elder 'Onem Eye'" and no pick would match. A base
    name inside a unit name is split into two literals ('...On' .. 'e...'), which the renamer passes and Lua joins."""
    out = name.replace("'", "\\'")
    return re.sub(r"\b(One|Two|Three)\b", lambda m: m.group(1)[:-1] + "' .. '" + m.group(1)[-1], out)


def pick(name, every=1, mx=8):
    """Select a unit as a player: re-pick by name until it is the target (a corpse of that name is picked too)."""
    n = esc(name)
    return until("if UnitName('target') ~= '%s' then TargetByName('%s', true) return false end return true" % (n, n),
                 every=every, mx=mx)


def clear_target():
    return lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")


def qt(kind, text):
    return {"E": "Expected: ", "F": "Must not: ", "P": "Premise: ", "S": "State: "}[kind] + text


def E(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, mn=None, mx=None,
      any_=None, before=None, without=None, premise=False, literal=False, when=None, when_log=None, per_caster=False, per_unit=False,
      latest=None):
    d = {"expect": text}
    if latest:
        d["latest"] = latest
    if any_:
        d["any"] = any_
    if without:
        d["without"] = without
    d["log"] = log
    if anchor:
        d["anchor_on"] = anchor
        d["anchor_log"] = anchor_log
    if after:
        d["after"] = after
    if plus is not None:
        d["anchor_plus"] = plus
    if within is not None:
        d["within"] = within
    if before:
        d["before"] = before
    if mn is not None:
        d["min"] = mn
    if mx is not None:
        d["max"] = mx
    if premise:
        d["premise"] = True
    if literal:
        d["literal"] = True
    if per_caster:
        d["per_caster"] = True
    if per_unit:
        d["per_unit"] = True
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    d["quote"] = qt("P" if premise else "E", quote)
    return d


def F(text, log="wire", after=None, within=None, quote="", anchor=None, anchor_log="wire", plus=None, without=None,
      before=None, premise=False, literal=False, any_=None, latest=None, when=None, when_log=None):
    d = {"forbid": text}
    if latest:
        d["latest"] = latest
    if any_:
        d["any"] = any_
    if without:
        d["without"] = without
    d["log"] = log
    if anchor:
        d["anchor_on"] = anchor
        d["anchor_log"] = anchor_log
    if after:
        d["after"] = after
    if plus is not None:
        d["anchor_plus"] = plus
    if within is not None:
        d["within"] = within
    if before:
        d["before"] = before
    if premise:
        d["premise"] = True
    if literal:
        d["literal"] = True
    if when:
        d["when"] = when
        if when_log:
            d["when_log"] = when_log
    d["quote"] = qt("P" if premise else "F", quote)
    return d


def FERR(after, quote="a console error while the card plays"):
    return {"forbid_err": True, "log": "console", "after": after, "quote": qt("F", quote)}


def wrap_comment(prefix, text, width=118):
    out, line = [], prefix
    for word in text.split():
        if len(line) + 1 + len(word) > width and line.strip() != prefix.strip():
            out.append(line)
            line = prefix + word
        else:
            line = line + (" " if line != prefix else "") + word
    out.append(line)
    return out


def timeout_of(seconds):
    return int(math.ceil((seconds * 1.3 + 150) / 10.0)) * 10


def duration_of(seconds):
    return "s" if seconds < 120 else "m" if seconds < 600 else "l" if seconds < 1800 else "x"

def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    out = [setup]
    for i, st in enumerate(steps, 1):
        mk = "s%d" % i
        st.actions = [mark(mk)] + st.actions
        st.checks = list(st.checks) + ([dict(FERR(mk), **({"before": st.ferr_before} if st.ferr_before else {}))] if st.ferr else [])
        out.append(st)
    return out


def put(path, text):
    """Write a card (LF line ends); a file that already holds exactly this text is left alone."""
    old = None
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            old = f.read()
    if old == text:
        return
    DIRTY.append(path)
    if CHECK_ONLY:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


class Step:
    def __init__(self, name, text, actions, checks=None, control=False, timeout=None, ferr=True, ferr_before=None):
        self.name = name
        self.ferr = ferr
        self.ferr_before = ferr_before
        self.text = text
        self.actions = actions
        self.checks = checks or []
        self.control = control
        self.timeout = timeout


# ==== the floor table (no literal teleport point: the stand is built in Lua from the boss's own path; the table is kept so the generator checks like its siblings)
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "no_floor.tsv"), "test-cases/Nerubian-Overseer/no_cards.py", check=CHECK_ONLY)

# ==== Nerubian Overseer pieces
BOSS, BOSS_ENTRY, BOSS_GUID = "Nerubian Overseer", 16184, 54112
NERUBLING, NERUBLING_ENTRY = "Nerubling", 51539
ROWS_AI = ["AggressorAI", "CreatureEventAI", "ReactorAI", "NullCreatureAI", "PassiveAI", "GuardAI"]
CLS_BOSS = ("boss_nerubian_overseerAI", ROWS_AI)
SEEK_TICKS = 520  # the seek loop's ticks of 1 s: one loop of the boss's path (1135 yd at 2.5 yd/s, about 454 s) and a margin
ATT = "attack start by %d on player" % BOSS_ENTRY

# the boss's own 150-point waypoint path (creature_movement 54112): ground the boss walks, so a stand on it is open and walkable
PATH = [
    (2813.27, -2498.63, 84.3427),
    (2815.08, -2503.54, 84.2641),
    (2816.13, -2507.98, 84.1783),
    (2818.6, -2515.01, 83.6004),
    (2820.55, -2518.64, 83.9664),
    (2823.25, -2523.09, 84.6308),
    (2824.66, -2524.83, 84.7557),
    (2825.82, -2527.59, 84.0879),
    (2825.58, -2531.3, 83.4652),
    (2823.77, -2536.98, 82.5927),
    (2822.4, -2540.05, 81.9023),
    (2819.27, -2547.63, 80.1863),
    (2820.13, -2552.76, 80.2999),
    (2821.69, -2558.92, 81.4003),
    (2824.38, -2566.25, 82.5591),
    (2827.84, -2571.97, 83.6893),
    (2830.36, -2574.79, 84.652),
    (2835.84, -2579.83, 84.9647),
    (2842.54, -2585.77, 86.0616),
    (2847.84, -2589.87, 86.7616),
    (2853.88, -2592.73, 87.7646),
    (2859.47, -2592.73, 87.9019),
    (2866.9, -2591.94, 88.0767),
    (2873.57, -2591.46, 88.9399),
    (2880.88, -2592.87, 89.0804),
    (2888.47, -2594.73, 89.3755),
    (2891.66, -2597.91, 89.2563),
    (2896.95, -2604.64, 88.9782),
    (2900.01, -2608.89, 89.1272),
    (2904.06, -2613.76, 89.5981),
    (2908.26, -2619, 90.1537),
    (2909.63, -2621.67, 90.853),
    (2911.18, -2628.21, 92.2836),
    (2912, -2634.88, 92.2949),
    (2912.93, -2643.05, 91.7254),
    (2913.77, -2645.9, 91.9305),
    (2915.4, -2650.04, 92.671),
    (2917.1, -2653.33, 93.1258),
    (2920.95, -2658.84, 94.7672),
    (2925.01, -2662.69, 95.2798),
    (2929.36, -2666.16, 95.3605),
    (2933.38, -2668.92, 95.9881),
    (2939.24, -2674.69, 97.9025),
    (2938.22, -2679.83, 96.9406),
    (2936.59, -2687.49, 95.4705),
    (2936.48, -2693.8, 95.3434),
    (2938.22, -2697.92, 95.8968),
    (2942.04, -2702.96, 96.051),
    (2946.2, -2706.71, 96.4132),
    (2952.9, -2710.01, 96.681),
    (2959.79, -2712.88, 98.2226),
    (2963.49, -2713.53, 98.7421),
    (2970.74, -2715.3, 99.7509),
    (2976.19, -2717.76, 99.8869),
    (2981.95, -2721.16, 100.587),
    (2981.41, -2727.49, 99.9195),
    (2980.93, -2734.56, 99.4267),
    (2980.58, -2742.36, 99.03),
    (2980.68, -2751.35, 99.3022),
    (2984.12, -2755.29, 99.3808),
    (2988.82, -2760.06, 98.5965),
    (2993.67, -2762, 98.2922),
    (3000.56, -2759.16, 99.3932),
    (3006.88, -2755.85, 99.1207),
    (3012.62, -2754.23, 99.8455),
    (3017.58, -2758.72, 99.5601),
    (3024.24, -2764.72, 99.6006),
    (3031.58, -2769.87, 100.286),
    (3037.8, -2774.51, 101.364),
    (3040.05, -2776.45, 102.641),
    (3043.32, -2779.47, 103.302),
    (3048.13, -2784.17, 103.811),
    (3051.64, -2788.01, 104.197),
    (3047.21, -2793.06, 103.845),
    (3041.13, -2799.64, 103.628),
    (3035.77, -2805.37, 103.438),
    (3029.01, -2815.64, 104.141),
    (3031.28, -2810.13, 103.617),
    (3033.74, -2804.7, 103.369),
    (3039.53, -2800.01, 103.549),
    (3050.07, -2789.48, 103.898),
    (3046.89, -2783.56, 103.706),
    (3042.7, -2777.88, 103.258),
    (3036.04, -2773.74, 100.623),
    (3029.14, -2768.66, 100.009),
    (3020.64, -2761.37, 99.5954),
    (3013.21, -2755.11, 99.7324),
    (3003.57, -2756.14, 99.246),
    (2993.75, -2760.71, 98.2374),
    (2988.18, -2758.28, 98.9822),
    (2981.23, -2752.62, 99.4831),
    (2981.41, -2742.19, 99.1745),
    (2981.82, -2730.34, 99.7679),
    (2980.75, -2720, 100.261),
    (2970.81, -2714.94, 99.7301),
    (2951.52, -2710.47, 96.621),
    (2944.05, -2704.28, 96.22),
    (2936.86, -2695.72, 95.486),
    (2937.38, -2686.07, 95.6646),
    (2938.48, -2679.44, 97.1044),
    (2938.91, -2670.57, 97.9369),
    (2930.63, -2665.55, 95.5091),
    (2924.67, -2662.45, 95.2467),
    (2918.24, -2654.18, 93.289),
    (2913.76, -2647.28, 92.191),
    (2912.92, -2638.37, 92.3368),
    (2912, -2630.95, 92.3413),
    (2909.08, -2620.2, 90.5207),
    (2903.4, -2613.26, 89.5274),
    (2897.32, -2605.69, 88.9325),
    (2891.38, -2599.04, 89.1159),
    (2884.72, -2592, 89.4101),
    (2875.04, -2592.02, 88.8846),
    (2865.68, -2591.97, 88.0899),
    (2854.15, -2591.63, 87.6599),
    (2848.04, -2588.83, 86.9973),
    (2839.7, -2583.23, 85.6494),
    (2833.91, -2577.48, 84.9946),
    (2826.63, -2568.49, 82.8599),
    (2822.69, -2560.45, 81.549),
    (2819.5, -2551.27, 80.0759),
    (2820.39, -2545, 80.9524),
    (2825.35, -2537.53, 82.6147),
    (2826.96, -2528.35, 83.8327),
    (2825.37, -2524.16, 84.7707),
    (2819.22, -2515.72, 83.6197),
    (2816.73, -2508.67, 84.1512),
    (2813.36, -2499.17, 84.3273),
    (2808.65, -2494.42, 84.0609),
    (2799.94, -2492.34, 83.5718),
    (2792.01, -2494.46, 83.2966),
    (2784.67, -2498.12, 82.7377),
    (2776.95, -2500.9, 81.7414),
    (2769.48, -2501.14, 79.8956),
    (2762.62, -2495.41, 77.9604),
    (2758.46, -2488.34, 76.1552),
    (2754.46, -2481.59, 75.4258),
    (2750.36, -2477.22, 74.4275),
    (2746.31, -2472.8, 74.9482),
    (2738.43, -2464.84, 73.1691),
    (2743.32, -2469.42, 74.42),
    (2748.92, -2474.91, 74.7731),
    (2755.22, -2481.78, 75.4385),
    (2759.26, -2489.37, 76.4358),
    (2764.54, -2497.05, 78.5331),
    (2771.9, -2502.16, 80.521),
    (2779.22, -2500.77, 82.2951),
    (2789.01, -2496.2, 83.1395),
    (2799.38, -2491.09, 83.4916),
    (2807.96, -2493.61, 84.0141),
]
# the hostile spawns in the boss's stretch of map 0 (x 2680..3090, y -2860..-2420; factions 21 and 14, the boss left out), from the spawn and template rows of
# 1181dev: (x, y, reach), reach = the spawn's wander radius + the aggro radius of its level against a level-60 player (20 yd + level - 60, at least 5).
# The neutral ones (Plagued Swine and Carrion Grub, faction 7; the boar and lynx cubs, 189) and the friendly Augustus and Egan pull nobody and are left out.
MOBS = [
    (2981.68, -2680.12, 19),  # Crypt Horror, level 57, wander 2
    (2889.24, -2565.42, 17),  # Crypt Horror, level 57, wander 0
    (2890.03, -2571.24, 17),  # Crypt Horror, level 57, wander 0
    (2887.93, -2636.99, 19),  # Crypt Horror, level 57, wander 2
    (2891.12, -2631.56, 23),  # Crypt Slayer, level 58, wander 5
    (2997.33, -2703.77, 19),  # Crypt Horror, level 57, wander 2
    (2868.08, -2544.9, 20),  # Crypt Walker, level 55, wander 5
    (2759.4, -2516.71, 17),  # Crypt Horror, level 57, wander 0
    (2793.46, -2523.29, 18),  # Crypt Slayer, level 58, wander 0
    (2977.84, -2746.88, 15),  # Crypt Fiend, level 53, wander 2
    (2868.93, -2535.94, 17),  # Crypt Horror, level 57, wander 0
    (2856.41, -2539.46, 17),  # Crypt Horror, level 57, wander 0
    (2994.12, -2764.2, 18),  # Crypt Walker, level 55, wander 3
    (2931.89, -2693.33, 15),  # Crypt Walker, level 55, wander 0
    (2967.31, -2674.48, 18),  # Crypt Slayer, level 58, wander 0
    (2972.36, -2671.38, 18),  # Crypt Slayer, level 58, wander 0
    (2855.04, -2564.61, 22),  # Crypt Horror, level 57, wander 5
    (2915.54, -2647.01, 17),  # Crypt Walker, level 55, wander 2
    (3012.34, -2741.36, 16),  # Crypt Fiend, level 53, wander 3
    (2950.29, -2715, 13),  # Crypt Fiend, level 53, wander 0
    (2926.24, -2623.36, 19),  # Crypt Horror, level 57, wander 2
    (2936.86, -2666.81, 17),  # Crypt Walker, level 55, wander 2
    (2938.84, -2697.49, 20),  # Crypt Walker, level 55, wander 5
    (2762.68, -2494.09, 16),  # Crypt Fiend, level 53, wander 3
    (2831.96, -2528.18, 17),  # Crypt Walker, level 55, wander 2
    (2815.56, -2547.53, 15),  # Crypt Fiend, level 53, wander 2
    (2795.34, -2493.56, 16),  # Crypt Fiend, level 53, wander 3
    (2832.42, -2577.52, 15),  # Crypt Fiend, level 53, wander 2
    (2783.7, -2499.99, 20),  # Crypt Horror, level 57, wander 3
    (2903.11, -2614.67, 17),  # Crypt Walker, level 55, wander 2
    (2968.51, -2754.77, 13),  # Scourge Soldier, level 53, wander 0
    (3016.32, -2830.38, 16),  # Torn Screamer, level 53, wander 3
    (3002.71, -2831.88, 17),  # Cannibal Ghoul, level 54, wander 3
    (2683.78, -2425.31, 23),  # Plaguehound Runt, level 53, wander 10
    (2978.03, -2828.08, 23),  # Crypt Fiend, level 53, wander 10
    (2947.38, -2844.13, 18),  # Crypt Fiend, level 53, wander 5
    (3014.24, -2830.02, 14),  # Cannibal Ghoul, level 54, wander 0
    (3003.82, -2829.85, 13),  # Scourge Soldier, level 53, wander 0
    (2946.7, -2808.76, 18),  # Crypt Fiend, level 53, wander 5
    (2962.68, -2735.41, 24),  # Cannibal Ghoul, level 54, wander 10
    (2965.59, -2783.07, 23),  # Crypt Fiend, level 53, wander 10
    (2899.38, -2780.73, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2873.51, -2812.92, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2782.37, -2820.91, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2696.38, -2783.47, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2687.1, -2769.28, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2730.28, -2620.41, 15),  # Overzealous Student, level 55, wander 0
    (2718.13, -2624.65, 17),  # Failed Student Experiment, level 54, wander 3
    (2742.58, -2625.16, 17),  # Failed Student Experiment, level 54, wander 3
    (2753.64, -2631.39, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2757, -2636.39, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2779.94, -2616.49, 15),  # Overzealous Student, level 55, wander 0
    (2768.39, -2612.91, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2777.21, -2629.49, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2770.82, -2626.32, 14),  # Failed Student Experiment, level 54, wander 0
    (2770.54, -2607.37, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2788.76, -2608.75, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2784.56, -2630.25, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2789.29, -2604.95, 15),  # Overzealous Student, level 55, wander 0
    (2773.47, -2602.88, 14),  # Failed Student Experiment, level 54, wander 0
    (2767.13, -2624.91, 14),  # Failed Student Experiment, level 54, wander 0
    (2770.4, -2629.86, 15),  # Overzealous Student, level 55, wander 0
    (2789.28, -2631.65, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2763.56, -2612.69, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2793.53, -2619.72, 14),  # Failed Student Experiment, level 54, wander 0
    (2790.14, -2632.93, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2763.52, -2614, 18),  # Dean LeGuin, level 58, wander 0
    (2780.64, -2596.51, 14),  # Failed Student Experiment, level 54, wander 0
    (2785.94, -2597.72, 14),  # Failed Student Experiment, level 54, wander 0
    (2794.98, -2607.34, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2801.25, -2618.06, 15),  # Overzealous Student, level 55, wander 0
    (2799.59, -2624.85, 15),  # Overzealous Student, level 55, wander 0
    (2779.42, -2638.45, 14),  # Failed Student Experiment, level 54, wander 0
    (2772.32, -2637.52, 14),  # Failed Student Experiment, level 54, wander 0
    (2764.16, -2627.76, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2769.24, -2601.94, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2779.06, -2716.72, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2771.87, -2724.52, 15),  # Overzealous Student, level 55, wander 0
    (2780.13, -2711.31, 15),  # Overzealous Student, level 55, wander 0
    (2817.44, -2683.88, 15),  # Overzealous Student, level 55, wander 0
    (2757.23, -2670.77, 17),  # Failed Student Experiment, level 54, wander 3
    (2732.84, -2725.4, 17),  # Failed Student Experiment, level 54, wander 3
    (2698.17, -2664.19, 17),  # Failed Student Experiment, level 54, wander 3
    (2692.07, -2713.72, 15),  # Bonereaver Sentinel, level 55, wander 0
    (2707.25, -2717.34, 15),  # Overzealous Student, level 55, wander 0
    (2700.53, -2732.23, 15),  # Overzealous Student, level 55, wander 0
    (2692.04, -2738.59, 15),  # Overzealous Student, level 55, wander 0
]

LUA_TABLES = ("trtP = { " + ", ".join("{ %g, %g, %g }" % p for p in PATH) + " } "
              "trtM = { " + ", ".join("{ %g, %g, %g }" % m for m in MOBS) + " } return 'no tables'")

LUA_NO = (
    "trtEx = {} trtDie = {} trtGX = nil trtGY = nil trtGZ = nil trtNi = nil trtAi = nil trtSwing = nil trtA = nil trtArm = false trtNd = 0 trtNbS = 0 trtNbQ = 0 trtSq = 0 trtSw = 0 trtSn = 0 trtStand = 'no stand=unread' "
    # the fight's clock: PLAYER_REGEN_DISABLED (One enters combat the moment the boss attacks him) sets trtA on its first fire after the Fight arms it (trtArm)
    # the record: the boss emote text (a raid boss emote from the exploded player; the plain word `explodes` is looked for in the emote and yell events too, so a client that
    # files it elsewhere still counts it), the `.gps` parse, the replies of `.npc info` and `.npc aiinfo` by their first field, the "X dies." lines, and
    # the player's auto-attack state (PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT: AttackTarget() toggles it, so trtswing() starts it only when it is off)
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') "
    "for _, e in ipairs({ 'CHAT_MSG_RAID_BOSS_EMOTE', 'CHAT_MSG_MONSTER_EMOTE', 'CHAT_MSG_MONSTER_YELL', 'CHAT_MSG_SYSTEM', 'CHAT_MSG_COMBAT_HOSTILE_DEATH', "
    "'CHAT_MSG_COMBAT_FRIENDLY_DEATH', 'PLAYER_ENTER_COMBAT', 'PLAYER_LEAVE_COMBAT', 'PLAYER_REGEN_DISABLED' }) do trtW:RegisterEvent(e) end "
    "trtW:SetScript('OnEvent', function() "
    "if event == 'PLAYER_ENTER_COMBAT' then trtSwing = true elseif event == 'PLAYER_LEAVE_COMBAT' then trtSwing = false elseif event == 'PLAYER_REGEN_DISABLED' then if trtArm and not trtA then trtA = GetTime() trtArm = false end else "
    "local m = tostring(arg1) if event == 'CHAT_MSG_SYSTEM' then "
    "local _, _, x, y, z = string.find(m, 'X: ([%-%d%.]+)%s+Y: ([%-%d%.]+)%s+Z: ([%-%d%.]+)') "
    "if x then trtGX = tonumber(x) trtGY = tonumber(y) trtGZ = tonumber(z) end "
    "if string.find(m, 'npcFlags: ', 1, true) then trtNi = GetTime() end if string.find(m, 'AIName: ', 1, true) then trtAi = GetTime() end "
    "elseif event == 'CHAT_MSG_COMBAT_HOSTILE_DEATH' or event == 'CHAT_MSG_COMBAT_FRIENDLY_DEATH' then local _, _, nm = string.find(m, '^(.+) dies%.') "
    "if nm then trtDie[nm] = (trtDie[nm] or 0) + 1 end "
    "elseif string.find(m, 'explodes', 1, true) then table.insert(trtEx, GetTime()) end end end) end "
    "trtEx = {} trtDie = {} return 'no watch' end "
    # the emotes heard between lo and hi seconds after the fight's clock trtA (-1 before the clock is set)
    "function trtexw(lo, hi) if not trtA then return -1 end local n = 0 for i = 1, table.getn(trtEx) do local d = trtEx[i] - trtA "
    "if d >= lo and d <= hi then n = n + 1 end end return n end "
    # the player's health class: high above 100000 (the pool of `.modify hp 500000`), low at 1 hp or less (god mode's floor), else mid
    "function trthp() local h = UnitHealth('player') if h > 100000 then return 'high' elseif h <= 1 then return 'low' end return 'mid' end "
    # a unit as the lead sees it: the selected unit is the name, alive, in or out of combat
    "function trtunit(n) if UnitName('target') ~= n then return 'no unit=wrong ' .. tostring(UnitName('target')) end "
    "if UnitHealth('target') <= 0 then return 'no unit=dead' end return 'no unit=ok ' .. (UnitAffectingCombat('target') and 'fight' or 'idle') end "
    # the swing: started once and only in reach (9.9 yd), never toggled off
    "function trtswing() if not trtSwing then AttackTarget() end return tostring(trtSwing) end "
    # one tick that puts the lead back on the boss after a read on himself: the boss picked by name and in reach (the face and the swing follow)
    "function trtback() if UnitName('target') ~= '" + BOSS + "' or UnitHealth('target') <= 0 then TargetByName('" + BOSS + "', true) return false end "
    "if CheckInteractDistance('target', 3) then return true end return false end "
    # the clearance of a spot: its distance to the nearest hostile spawn less that spawn's reach (wander + aggro radius); below 0 the spot pulls it
    "function trtclr(x, y) local c = 100000 for j = 1, table.getn(trtM) do local m = trtM[j] local ex = x - m[1] local ey = y - m[2] "
    "local e = math.sqrt(ex * ex + ey * ey) - m[3] if e < c then c = e end end return c end "
    # the stand: a point of the boss's own path 34 to 46 yd from the boss; its clearance is the least of the stand, four points of the straight way to the boss and the
    # boss's own path for 70 yd ahead of it (it walks on about 12 s before `.gm off` and while One runs in: the pull and the fight happen there); the widest is taken, and only at 3 yd or more
    # it is sent as a `.go xyz` (a GM line); otherwise the answer is 'near' or 'none' and the seek loop reads the boss's spot again
    "function trtstand(bx, by) local n = table.getn(trtP) local bi = 1 local bd = 100000000 for i = 1, n do local p = trtP[i] "
    "local d = (p[1] - bx) * (p[1] - bx) + (p[2] - by) * (p[2] - by) if d < bd then bd = d bi = i end end "
    "local ca = trtclr(bx, by) local k = bi local run = 0 while run < 70 do local k2 = k + 1 if k2 > n then k2 = 1 end local pa = trtP[k] local pb = trtP[k2] "
    "local ex = pa[1] - pb[1] local ey = pa[2] - pb[2] run = run + math.sqrt(ex * ex + ey * ey) k = k2 local c = trtclr(pb[1], pb[2]) if c < ca then ca = c end end "
    "local best = nil local bs = -100000 for i = 1, n do local p = trtP[i] local dx = p[1] - bx local dy = p[2] - by local d = math.sqrt(dx * dx + dy * dy) "
    "if d >= 34 and d <= 46 then local c = ca for s = 0, 4 do local e = trtclr(p[1] - dx * s / 4, p[2] - dy * s / 4) if e < c then c = e end end "
    "if c > bs then bs = c best = p end end end "
    "if not best then return 'no stand=none' end if bs < 3 then return 'no stand=near clear=' .. string.format('%.1f', bs) end trtSX = best[1] trtSY = best[2] "
    "SendChatMessage('.go xyz ' .. best[1] .. ' ' .. best[2] .. ' ' .. best[3], 'SAY') return 'no stand=ok clear=' .. string.format('%.1f', bs) end "
    # the seek loop, one state a tick: the hop to the boss's live spot, the boss picked by name (the pick reaches the server before the next line), its `.gps`, the
    # stand; while no clear stand exists the loop starts again (the boss walks about 10 yd a round)
    "function trtseek() if trtSq == 0 then SendChatMessage('.go creature " + str(BOSS_GUID) + "', 'SAY') trtSq = 1 return false end "
    "if trtSq == 1 then TargetByName('" + BOSS + "', true) trtSq = 2 return false end "
    "if trtSq == 2 then if UnitName('target') ~= '" + BOSS + "' then trtSq = 1 return false end trtGX = nil SendChatMessage('.gps', 'SAY') trtSq = 3 trtSw = 0 return false end "
    "if trtGX == nil then trtSw = trtSw + 1 if trtSw > 5 then trtSq = 0 end return false end "
    "trtStand = trtstand(trtGX, trtGY) trtSn = trtSn + 1 if string.find(trtStand, 'no stand=ok', 1, true) then return true end trtSq = 0 return false end "
    # the Restore's loop: the Nerublings picked by name one tick, killed the next (the pick reaches the server before the line), until three picks in a row find none
    "function trtnb() if trtNbS == 1 then trtNbS = 0 if UnitExists('target') and UnitName('target') == '" + NERUBLING + "' and UnitHealth('target') > 0 then "
    "SendChatMessage('.die', 'SAY') trtNd = trtNd + 1 trtNbQ = 0 return false end trtNbQ = trtNbQ + 1 if trtNbQ >= 3 then return true end return false end "
    "TargetByName('" + NERUBLING + "', true) trtNbS = 1 return false end "
    "return 'no helpers'")

GM_OFF = [say(".gm off", "One is a player again: the walk in, the pull and the fight are a player's"), w(1),
          say(".gm visible on", "One is visible first: a unit sees One as it sees any player"), w(1)]
SELF = lua("TargetUnit('player') return 'self'", "the GM command names One: `.list auras`, `.unaura`, `.modify hp` and `.gps` take the server's selection, One")
CLEAR = lua("ClearTarget() return 'clear'", "the GM pick goes: the next pick is a player's")
FACE = A({"face": "target"}, "a player turns to the unit he has selected before he swings")


def hold_until(var, secs, every=0.5, mx_extra=45, mk=None, c=None):
    """Hold the step until `secs` seconds after the stamp `var` (a clock global; never reached while it is nil, then the maximum ends the hold)."""
    return until("return %s ~= nil and GetTime() - %s >= %g" % (var, var, secs), every=every, mx=int((secs + mx_extra) / every), mk=mk, c=c)


def lread(tag, code, what, wait=1.0):
    return [mark(tag), lua(code, what), w(wait), mark(tag + "e")]


def pick_unit(name, every=0.5, mx=16):
    return [pick(name, every=every, mx=mx), w(0.5)]


def aiinfo_read(what, tag="ai"):
    """`.npc aiinfo` on the selected unit, the class the premise of every C++ / rows expectation, waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtAi = nil return 'no ai armed'"), mark(tag), say(".npc aiinfo", "FALLBACK, a GM read: W2, the AI class of %s, the world proof" % what),
            until("return trtAi ~= nil", every=0.25, mx=80, c="the `.npc aiinfo` reply, up to 20 s"), w(0.5), mark(tag + "e")]


def aiinfo_checks(cls, who, row_note, tag="ai"):
    return [E(cls[0], "chat", any_=cls[1], after=tag, before=tag + "e", mn=1, premise=True,
              quote="W2: %s answers `.npc aiinfo` with %s (the C++ world: the script's GetAI) or %s (the rows world: %s); neither, and the world cannot be judged" % (who, cls[0], " / ".join(cls[1]), row_note)),
            E("AIName: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="W2: the `.npc aiinfo` reply came (its class is the mode read, recorded in the chat log)")]


def npcinfo(tag, c):
    """`.npc info` on the selected unit; the reply waited for by an `until` (at most 20 s), never a `wait_for`."""
    return [lua("trtNi = nil return 'no ni armed'"), mark(tag), say(".npc info", c), until("return trtNi ~= nil", every=0.25, mx=80, c="the `.npc info` reply, up to 20 s"),
            w(0.5), mark(tag + "e")]


def auras_read(tag, what):
    """One's own auras by `.list auras` (self-pick first): marks `tag` .. `tag`e."""
    return [SELF, w(0.5), mark(tag), say(".list auras", "FALLBACK, a GM read: %s" % what), w(2), mark(tag + "e")]


def face_swing(wait):
    """Face the boss first (the pick is made, the hold is on), wait for the turn, then start the swing: a swing before the turn is refused."""
    return [FACE, w(wait), lua("return 'no swing ' .. trtswing()", "the swing starts once, after the turn, in reach")]


def back_on_boss(c="the lead is on the boss again, faced, and the swing starts in reach (a read on himself dropped both)"):
    return [until("return trtback()", every=0.5, mx=12, c=c)] + face_swing(0.5)


def aura_premise(tag):
    return E("Target unit has ", "chat", after=tag, before=tag + "e", mn=1, premise=True,
             quote="the `.list auras` read on One answers (`Target unit has N auras:`); otherwise its aura clauses cannot be judged")


def spell_by_boss(spell, plus, within, quote, mn=1, mx=None):
    return E("spell %d by %d" % (spell, BOSS_ENTRY), "wire", anchor=ATT, plus=plus, within=within, mn=mn, mx=mx, quote=quote)


AURAS = [29484, 24840, 24111, 25053, 28776]


def unaura_all():
    out = [SELF, w(0.5)]
    for sp in AURAS:
        out += [say(".unaura %d" % sp, "FALLBACK: the aura %d goes (One has it only by this card's fight)" % sp), w(0.5)]
    return out


# ---------------------------------------------------------------------------------------------------------------------------------------- no-overseer
def card_overseer():
    # ---- Setup
    acts = [mark("s0"), say(".gm on"), w(1),
            lua(LUA_TABLES, "the card's Lua tables: the boss's own path and the other spawns of its stretch (the stand is chosen from them)"),
            lua(LUA_NO, "the card's Lua helpers: the record of the emote, `.gps`, `.npc info`, `.npc aiinfo` and the \"dies\" lines, the swing, the stand, the Nerubling loop"),
            lua("trtHP0 = UnitHealthMax('player') return trtwatch() .. ' hp0=' .. trtHP0", "the record is armed; One's own health pool is kept for the Restore"),
            say(".god on", "FALLBACK, setup: god mode on in every card (a hit stops at 1 hp)"), w(1),
            say(".go creature %d" % BOSS_GUID, "FALLBACK, setup: the hop to the boss's live spot (no game_tele names the place; it walks a 150-point path)"), w(8)]
    acts += pick_unit(BOSS) + [lua("TargetByName('%s', true) if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'no setup respawn=sent' end return 'no setup respawn=none'" % (BOSS, BOSS),
                                   "FALLBACK, setup: a boss left dead by an earlier run is respawned (sent only while the selection is the dead boss)"), w(3)]
    acts += pick_unit(BOSS) + lread("v0", "return trtunit('%s')" % BOSS, "the boss: alive and out of combat after the hop")
    acts += npcinfo("ni0", "FALLBACK, a GM read: the boss's entry and faction")
    acts += aiinfo_read("the selected Nerubian Overseer")
    acts += unaura_all() + auras_read("a0", "One's own auras: none of the fight's before the run")
    acts += [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, setup: a 500000 pool (it sets health and max), so the explosion's kill shows as a fall from above 100000 to 1 hp under god mode"), w(1)]
    acts += lread("hp0", "return 'no hp0 max=' .. (UnitHealthMax('player') >= 500000 and 'ok' or 'low') .. ' hp=' .. trthp() .. ' end'", "the pool is 500000: health high")
    acts += [lua("trtSq = 0 trtSw = 0 trtSn = 0 trtSX = nil trtStand = 'no stand=unread' return 'no seek armed'", "the seek loop is armed"),
             until("return trtseek()", every=1, mx=SEEK_TICKS,
                   c="FALLBACK, setup: the hop to the boss's live spot, its `.gps` and the stand, a round of about 4 s, again until a stand clears every hostile spawn's reach by 3 yd "
                     "(the boss's clear stretch is about 80 yd of its 1135 yd loop, which it walks in about 454 s); at most %d s" % SEEK_TICKS), w(4)]
    acts += lread("sk", "return tostring(trtStand) .. ' rounds=' .. trtSn .. ' end'", "the stand's answer: ok with its clearance, or near / none when the loop ran out", wait=0.5)
    acts += [SELF, w(0.5), lua("trtGX = nil trtGY = nil trtGZ = nil return 'no st armed'"), mark("p1"), say(".gps", "FALLBACK, a GM read: One's place, the stand's landing"),
             until("return trtGX ~= nil", every=0.25, mx=40, c="the `.gps` reply, up to 10 s"), w(0.5),
             lua("if not (trtGX and trtSX) then return 'no st noread' end local d = math.sqrt((trtGX - trtSX) ^ 2 + (trtGY - trtSY) ^ 2) "
                 "if d <= 3 then return 'no st ok d=' .. string.format('%.1f', d) end return 'no st off d=' .. string.format('%.1f', d)", "the distance of One's place from the chosen stand"), w(1), mark("p1e")]
    acts += [CLEAR, w(0.5), mark("su")]
    chk = [E("no unit=ok idle", "lua", after="v0", before="v0e", mn=1, premise=True, quote="S1: the boss is alive and not in combat after the hop (a dead one is respawned first); otherwise cannot judge"),
           E("Entry: 16184", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the selected unit is entry 16184 (`.npc info`)"),
           E("Faction: 21.", "chat", after="ni0", before="ni0e", mn=1, premise=True, quote="S1: the boss is faction 21 (Scourge), hostile to both factions (`.npc info`)")]
    chk += aiinfo_checks(CLS_BOSS, "Nerubian Overseer", "no script is loaded: the default or EventAI class")
    chk += [E("no stand=ok", "lua", after="sk", before="ske", mn=1, premise=True,
              quote="the stand, its straight way to the boss and the boss's next 70 yd of path clear every hostile spawn's reach (wander + aggro radius) by 3 yd or more; "
                    "otherwise a crypt creature may join and the fight cannot be judged"),
            E("no st ok", "lua", after="p1", before="p1e", mn=1, premise=True, quote="the stand was reached: One stands within 3 yd of the chosen path point; otherwise the walk in cannot be judged"),
            aura_premise("a0")]
    chk += [F("id: %d " % sp, "chat", after="a0", before="a0e", premise=True,
              quote="One has no aura %d before the run (`.unaura` first); otherwise the fight's aura cannot be told from a leftover" % sp) for sp in AURAS[:4]]
    chk += [E("no hp0 max=ok hp=high", "lua", after="hp0", before="hp0e", mn=1, premise=True, quote="One's pool is 500000 and his health high; otherwise the explosion's kill cannot be read"),
            FERR("s0", "a console error while the Setup plays")]
    setup = Step("Setup", "Setup: the hop to the boss, god mode, the premises, the AI class recorded, a 500000 pool, a clear stand 34-46 yd off on the boss's own path", acts, chk, control=True, timeout=150 + SEEK_TICKS)

    # ---- Fight: the walk in, the pull (F15) and the timed abilities, anchored on the boss's own attack line
    a = [lua("trtA = nil trtArm = true trtEx = {} trtSwing = nil return 'no fight armed'", "armed: the fight's clock is set in the client when the boss's attack puts One in combat (PLAYER_REGEN_DISABLED)")] + list(GM_OFF) + [w(2)]
    a += pick_unit(BOSS) + [A({"melee": True}, "One holds melee with the boss (walks in from the stand, as a player does; it is the hold that brings him in reach)"),
                            wait_for("wire", ATT, 40, after="s1", c="F15: the boss attacks One on the way in (both worlds: the default AI attacks too), at most 40 s; its time is a"),
                            mark("a"), lua("trtArm = false if trtA then return 'no a client' end trtA = GetTime() return 'no a late'", "the clock is set by the client at the pull; only if the event never came is it stamped here, late, and the line says so")]
    a += [until("return trtback()", every=0.5, mx=40, c="the boss is picked and within 9.9 yd (never from beyond reach), at most 20 s")] + face_swing(1)
    a += [hold_until("trtA", 7, c="a+7")] + auras_read("a7", "One's own auras at a+7: Venom Spit 25053 (cast at a+5)") + back_on_boss()
    a += [hold_until("trtA", 18, c="a+18")] + auras_read("a18", "One's own auras at a+18: the web is not on yet (it comes at a+20)") + back_on_boss()
    a += [hold_until("trtA", 22.5, c="a+22.5")] + auras_read("a22", "One's own auras at a+22.5: the web 29484 is on (stun, put on at a+20)") + back_on_boss()
    a += [hold_until("trtA", 27.5, c="a+27.5")] + lread("r27", "return 'no r27 hp=' .. trthp() .. ' ex0=' .. trtexw(-5, 27) .. ' end'", "One's health class at a+27.5 and the explosion emotes before a+27", wait=0.5)
    a += [hold_until("trtA", 31, c="a+31")] + lread("r31", "return 'no r31 hp=' .. trthp() .. ' ex1=' .. trtexw(28, 30.5) .. ' end'", "One's health class at a+31 and the explosion emotes in a+28..a+30.5", wait=0.5)
    a += auras_read("a31", "One's own auras at about a+32: Poison Cloud 24840 (the cloud lands at the boss, One is in melee) and Corrosive Poison 24111 (cast at a+30)") + back_on_boss()
    a += [hold_until("trtA", 40, c="a+40")] + [SELF, w(0.5), say(".modify hp 500000", "FALLBACK, a+40: the pool is whole again for the second explosion (it sets health and max)"), w(1)] + back_on_boss()
    a += [hold_until("trtA", 46.5, c="a+46.5")] + auras_read("a46", "One's own auras at about a+47: the second web 29484 (put on at a+44)") + back_on_boss()
    a += [hold_until("trtA", 50.5, c="a+50.5")] + lread("r50", "return 'no r50 hp=' .. trthp() .. ' end'", "One's health class at a+50.5", wait=0.5)
    a += [hold_until("trtA", 54, c="a+54")] + lread("r54", "return 'no r54 hp=' .. trthp() .. ' ex2=' .. trtexw(51, 53.5) .. ' end'", "One's health class at a+54 and the explosion emotes in a+51..a+53.5", wait=0.5)
    a += [hold_until("trtA", 62, c="a+62: the last window (the second Corrosive Poison, a+59..a+61.5) is over"), A({"melee": False}, "the melee hold ends")]
    c = [E(ATT, "wire", after="s1", within=45, mn=1, quote="F15: the boss attacks One (wire `attack start by 16184 on player`; melee itself is not on the wire); both worlds, the default AI attacks too"),
         F("attack start by", "wire", anchor=ATT, plus=0, within=62, without=["attack start by %d " % BOSS_ENTRY, "attack start by %d " % NERUBLING_ENTRY, "attack start by player"],
           quote="Pull: no creature but the boss and its Nerublings attacks One in a..a+62 (One's own swing, `attack start by player`, is not an attacker; the stand clears every hostile spawn's reach; a crypt creature pulled on the way in is named here)"),
         F("no a late", "lua", after="a", within=15, quote="the clock of every Lua read is the client's own combat start at the pull; a stamp made late by the wait's polling is a late clock and the reads cannot be judged"),
         # F1
         spell_by_boss(25053, 4, 2.5, "F1: Venom Spit 25053 in a+4..a+6.5 (`bno:145-151`, 5000 ms from the first update with a victim; triggered, so the line is the spell go)"),
         spell_by_boss(25053, 34, 2.5, "F1: the second Venom Spit 25053 in a+34..a+36.5 (every 30 s, `bno:150`)"),
         aura_premise("a7"),
         E("id: 25053 ", "chat", after="a7", before="a7e", mn=1, quote="F1: Venom Spit's poison 25053 is on One at a+7 (`.list auras`)"),
         # F2
         spell_by_boss(20603, 14, 2.5, "F2: the first Shadow Shock 20603 in a+14..a+16.5 (`bno:161-167`, 15000 ms)"),
         E("spell 20603 by %d" % BOSS_ENTRY, "wire", anchor="spell 20603 by %d" % BOSS_ENTRY, plus=7, within=6.5, mn=1,
           quote="F2: the next Shadow Shock comes 7 to 13.5 s after the first (`urand(8000, 12000)`, `bno:166`)"),
         E("spell 20603 by %d hit on player" % BOSS_ENTRY, "wire", any_=["spell 20603 by %d miss on player" % BOSS_ENTRY], anchor=ATT, plus=14, within=48, mn=4, mx=6,
           quote="F2: four to six Shadow Shocks 20603 on One in a+14..a+62 (the first at 15 s, then every 8 to 12 s; the shock is a 20 yd area, so only One's line of each cast is counted)"),
         # F4
         aura_premise("a18"),
         F("id: 29484 ", "chat", after="a18", before="a18e", quote="F4: no web 29484 on One at a+18 (the first spray is at a+20, `bno:117-124`)"),
         aura_premise("a22"),
         E("id: 29484 ", "chat", after="a22", before="a22e", mn=1,
           quote="F4: the web 29484 is on One at a+22.5: the spray put it on the farthest threat-list player under 45 yd, alone the tank (`bno:119-121`, `AddAura`, `U:11382`)"),
         aura_premise("a46"),
         E("id: 29484 ", "chat", after="a46", before="a46e", mn=1, quote="F4: the second web 29484 is on One at a+46.5 (24 s after the first, `bno:123`)"),
         # F8, F9
         E("ex0=0", "lua", after="r27", before="r27e", mn=1, quote="F8: no \"explodes\" emote in a..a+27 (the first explosion is 9 s after the first spray, `bno:125-143`)"),
         E("ex1=1 ", "lua", after="r31", before="r31e", mn=1,
           quote="F8, F9: the boss emote \"One explodes.\" (a CHAT_MSG_RAID_BOSS_EMOTE from the exploded player, `bno:83`, `Obj:3214-3226`; benilla, unverified) once in a+28..a+30.5"),
         E("ex2=1 ", "lua", after="r54", before="r54e", mn=1, quote="F8, F9: the same emote once in a+51..a+53.5 (8 s after the second spray)"),
         # F10
         spell_by_boss(24840, 28, 2.5, "F10: Poison Cloud 24840 in a+28..a+30.5 (cast at the exploding target, placed at the boss: `bno:84`, `st`)"),
         spell_by_boss(24840, 51, 2.5, "F10: Poison Cloud 24840 again in a+51..a+53.5"),
         aura_premise("a31"),
         E("id: 24840 ", "chat", after="a31", before="a31e", mn=1, quote="F10: the cloud's aura 24840 is on One at about a+32 (the cloud lands at the boss and One stands in melee)"),
         # F3
         spell_by_boss(24111, 29, 2.5, "F3: Corrosive Poison 24111 in a+29..a+31.5 (`bno:153-159`, 30000 ms, on the victim)"),
         spell_by_boss(24111, 59, 2.5, "F3: the second Corrosive Poison 24111 in a+59..a+61.5"),
         E("id: 24111 ", "chat", after="a31", before="a31e", mn=1, quote="F3: Corrosive Poison 24111 is on One at about a+32 (`.list auras`)"),
         # F11
         E("hp=high", "lua", after="r27", before="r27e", mn=1, quote="F11: One's health is above 100000 at a+27.5 (the pool of `.modify hp 500000`; the web is on, the explosion not yet)"),
         E("hp=low", "lua", after="r31", before="r31e", mn=1,
           quote="F11: One's health is 1 or less at a+31: the explosion kills the web target by `DoKillUnit`, and a god-mode player stops at 1 hp (`bno:88`, `U:714`, `U:890-920`)"),
         E("hp=high", "lua", after="r50", before="r50e", mn=1, quote="F11: One's health is above 100000 at a+50.5 (healed at a+40)"),
         E("hp=low", "lua", after="r54", before="r54e", mn=1, quote="F11: One's health is 1 or less at a+54 (the second explosion, a+52)"),
         # F12
         E("seen %d" % NERUBLING_ENTRY, "wire", anchor=ATT, plus=28, within=3.5, mn=4, per_unit=True,
           quote="F12: four new Nerublings 51539 are seen in a+28..a+31.5 (four `SummonCreature` at the target's spot, `bno:91-100`)"),
         E("target %d -> player" % NERUBLING_ENTRY, "wire", anchor=ATT, plus=28, within=3.5, mn=4, per_caster=True,
           quote="F12: the four Nerublings go for One in a+28..a+31.5 (one `target 51539 -> player` per Nerubling at its creation; they open with spell 28776, so no `attack start` is on the wire; alone One is the nearest threat-list player, `bno:90`, `bno:97-98`)"),
         E("seen %d" % NERUBLING_ENTRY, "wire", anchor=ATT, plus=51, within=3.5, mn=4, per_unit=True, quote="F12: four more new Nerublings are seen in a+51..a+54.5 (the second explosion)"),
         E("target %d -> player" % NERUBLING_ENTRY, "wire", anchor=ATT, plus=51, within=3.5, mn=4, per_caster=True, quote="F12: the four of the second explosion go for One in a+51..a+54.5 (`target 51539 -> player` per Nerubling)")]
    fight = Step("Fight", "Fight: the walk in, the pull, Venom Spit, Shadow Shock, Corrosive Poison, the web, the explosion with its emote, cloud, kill and four Nerublings, twice (F1-F4, F8-F12, F15)", a, c, timeout=260)

    # ---- Kill: the volley and the respawn (K1, K2)
    a = [lua("trtKd0 = trtDie['%s'] or 0 trtNi = nil return 'no kill armed'" % BOSS, "armed: the dies-lines already heard are not this kill's")]
    a += pick_unit(BOSS)
    a += [mark("d"), lua("if UnitName('target') == '%s' and UnitHealth('target') > 0 then SendChatMessage('.die', 'SAY') return 'no die=sent' end return 'no die=none'" % BOSS,
                         "FALLBACK, the kill (1284162 hp): `.die` on the boss (JustDied runs as at a player's kill), sent only while the living boss is the selection"), w(3)]
    a += pick_unit(BOSS) + npcinfo("n1", "FALLBACK, a GM read: the corpse's respawn line at about d+3 (`SpawnTime: Full:<delay> Remain:<left>`)")
    c = [E("no die=sent", "lua", after="d", within=3, mn=1, premise=True, quote="the `.die` went to the living boss and to no other unit; otherwise cannot judge"),
         E("npcFlags: ", "chat", after="n1", before="n1e", mn=1, premise=True, quote="the `.npc info` reply on the corpse came; otherwise its respawn line cannot be judged"),
         E("spell 28407 by %d" % BOSS_ENTRY, "wire", after="d", within=2, mn=1,
           quote="K1: Shadow Bolt Volley 28407 from the dying boss within 2 s of the kill (`bno:66`, triggered, a dead creature still casts it, `Sp:1789`)"),
         E("Full:5d", "chat", any_=["Full:6d", "Full:7d"], after="n1", before="n1e", mn=1,
           quote="K2: the corpse's respawn delay is 5 to 7 days (`urand(120 * HOUR, 168 * HOUR)`, `bno:68-78`; the reply is `SpawnTime: Full:<delay> Remain:<left>`, the delay's days 5d, 6d or 7d; the rows' three values 5, 6 and 7 days are the same days)")]
    kill = Step("Kill", "Kill: the boss dies: the volley at death and a respawn of 5 to 7 days (K1, K2)", a, c, timeout=120)

    # ---- Dies: exactly one dies-line (kept apart: green on both modes)
    a = lread("dk", "return 'no dk dies=' .. ((trtDie['%s'] or 0) - (trtKd0 or 0)) .. ' end'" % BOSS, "the dies-lines of the boss since the kill was armed", wait=0.5)
    c = [E("no dk dies=1 end", "lua", after="dk", before="dke", mn=1, quote="K1: exactly one \"Nerubian Overseer dies.\" line since the kill (count the \"dies\" lines, not \"You have slain\"; benilla, unverified)")]
    dies = Step("Dies", "Dies: one \"dies\" line for the boss (K1)", a, c, timeout=60)

    # ---- Restore
    a = [say(".gm on", "FALLBACK, cleanup: One is a GM for the clean-up"), w(1),
         lua("trtNd = 0 trtNbS = 0 trtNbQ = 0 return 'no nb armed'", "the Nerubling loop is armed"),
         until("return trtnb()", every=1, mx=60, c="FALLBACK, cleanup: every Nerubling in reach is picked by name and killed by `.die` (a pick one tick, the line the next), until three picks in a row find none, at most 60 s")]
    a += lread("nk", "return 'no nk n=' .. trtNd .. ' end'", "a record, not judged: the Nerublings killed by the loop")
    a += [lua("TargetByName('%s', true) return 'no nl pick'" % NERUBLING, "the last pick for the check below"), w(1)]
    a += lread("nl", "if UnitExists('target') and UnitName('target') == '%s' and UnitHealth('target') > 0 then return 'no nl alive' end return 'no nl none'" % NERUBLING,
               "no living Nerubling is left in reach")
    a += [CLEAR, w(0.5)] + pick_unit(BOSS)
    a += lread("rs", "if UnitName('target') == '%s' and UnitHealth('target') <= 0 then SendChatMessage('.respawn', 'SAY') return 'no rs=sent' end return 'no rs=none'" % BOSS,
               "FALLBACK, cleanup: the boss's corpse is respawned (`Respawn()` clears the saved respawn time and brings it back at the next tick, `Cr:2315-2334`), sent only while the selection is the dead boss")
    a += [say(".go creature %d" % BOSS_GUID, "FALLBACK, cleanup: the respawned boss stands at its spawn point, about 370 yd from the fight and out of the client's sight; One goes there so the client sees it again"), w(3),
          CLEAR, w(0.5)] + pick_unit(BOSS) + lread("ba", "return trtunit('%s')" % BOSS, "the boss is back: alive and selected")
    a += unaura_all()
    a += [SELF, w(0.5), lua("SendChatMessage('.modify hp ' .. trtHP0, 'SAY') return 'no hp restore ' .. trtHP0", "FALLBACK, cleanup: One's own health pool back (`.modify hp`, the value read in the Setup)"), w(1.5)]
    a += lread("hr", "return 'no hr max=' .. (UnitHealthMax('player') == trtHP0 and 'ok' or 'off') .. ' end'", "One's pool is his own again")
    a += auras_read("ar", "One's own auras after the `.unaura`s")
    c = [E("no nl none", "lua", after="nl", before="nle", mn=1, quote="Restore: no Nerubling is left alive in reach (every one killed by `.die`; a timed-or-corpse summon is gone with its corpse)"),
         E("no rs=sent", "lua", after="rs", before="rse", mn=1, premise=True, quote="the `.respawn` went to the dead boss; otherwise the boss is not put back and cannot be judged"),
         E("no unit=ok", "lua", after="ba", before="bae", mn=1, quote="Restore: the boss is alive again after the `.respawn`"),
         E("no hr max=ok", "lua", after="hr", before="hre", mn=1, quote="Restore: One's health pool is his own again"),
         aura_premise("ar")]
    c += [F("id: %d " % sp, "chat", after="ar", before="are", quote="Restore: the aura %d is off One again (`.unaura`; `.list auras`)" % sp) for sp in AURAS[:4]]
    restore = Step("Restore", "Restore: the Nerublings dead, the boss respawned, One's auras and pool as they were", a, c, timeout=200)

    steps = finish(setup, [fight, kill, dies, restore])
    add("no-overseer", "Overseer", "Nerubian Overseer: the world boss's web, explosion, spit, shock, poison and death volley on its timers, and its respawn (W2, F1-F4, F8-F12, K1, K2)",
        steps, 520, SETUP_WHY, HEADER_CARD, {})


SETUP_WHY = ("the fixed cost of the run: the hop to the boss, the premises, the AI read, the pool, the wait for the boss's clear stretch (up to one loop of its path) and the hop to a stand "
             "34-46 yd off (no game_tele names the place; the boss walks a path through crypt creatures)")
TRASH = ("n/a", "the boss walks a loop through a field of crypt creatures (87 hostile spawns in its stretch, SHEET open check 6); the Setup waits until the boss is on its clear stretch and stands One where "
         "the stand, the way in and the boss's next 70 yd clear every spawn's reach by 3 yd (a premise), and the Fight forbids any other attacker, so a pull of a crypt creature is named, not cleared")

HEADER_WORLD = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: i1 / i2 / w2, mod-wboss-nerubian-overseer loaded: the boss's script) and on a rows world (rows run: i3 / w1, the module not loaded). The world picks the mode; the card neither cleans nor switches it, "
    "and the AI read (`mark(\"ai\")`) records the boss's class as the world proof (W2). `depends` holds the module, the rows updates that write the boss's abilities (20261118770000, 20261118780000), the rows delta 20261118950000 and the harness crate. "
    "Quote keys: W / F / K / S / D = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; R1 = the rows package. "
    "Setup is the shortest legal way to the subject: the hop to the boss, god mode, the premises, the AI read, the pool, the wait for the boss's clear stretch and the hop to a stand; `.gm off` opens the Fight, and the walk in, the pull, the swing and the fight are a player's. "
    "The client's emote and \"dies\" texts and the `.npc info` line are benilla's and unverified until a first run records them, so every text is a tolerant substring or a server read. "
    "A read of a spawn or a despawn comes after `.gm off` and at least 2 s (a GM is sent what a player is not; an area trigger does not fire for a GM). "
    "Every window hangs on the boss's own attack line (`anchor_on`) or on a mark set inside its own step; the one `wait_for` is the pull's `attack start by 16184 on player`, which both modes produce (the default AI attacks too). "
    "The boss is unique and no other card uses it. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. The lab proof is `mark(\"ai\")` alone. ")

HEADER_CARD = [
    "Lead faction: One (Alliance): the boss is Scourge (faction 21), hostile to both factions: neutral content, no faction branch exists in the module. "
    "Measures W2, F1-F4, F8-F12, F15, K1 and K2 (SHEET 5.1: Setup; Fight with the pull in it; Kill; Dies; Restore). ",
    "NOT WITH a second run of this card on the same world, nor with any card that fights the boss (guid 54112; none exists): the boss and its Nerublings are this card's alone. "
    "The card changes no world-wide state (no event clock, overlay, time, restart or module switch), so it does not need its world alone. The kill saves the boss dead 5 to 7 days ahead "
    "(`SaveRespawnTime`, `bno:76-78`) only until the Restore's `.respawn` clears it; the delay it sets on the live object is met by the boss's next natural death alone, and the next run of this card "
    "sets it again with its own kill. ",
    "WHAT THE RESTORE UNDOES: the Nerublings (every one in reach killed by `.die`: they are timed-or-corpse summons and go with their corpse), the boss (its corpse is respawned by `.respawn`: `Respawn()` writes the saved respawn time 0 and brings it back at its spawn at the next tick, `Creature.cpp:2315-2334`), "
    "the auras (`.unaura` 29484, 24840, 24111, 25053, 28776), One's health pool (`.modify hp` to the value read in the Setup). "
    "What stays: god mode (every card keeps it; `.god off` is sent by no card but one whose subject is One's death), One's place at the boss's spawn point, and the boss's respawn delay of 5 to 7 days on the live object until the next restart (it holds for the next death too, as after any kill by a player; "
    "the spawn row's 5191 s is read again at the next start). The saved respawn row is the one thing to confirm on a first run (SHEET 7.4): the Restore's read is the boss alive again. ",
    "FALLBACKs: the hop, god mode, the stand's `.go xyz`, the `.modify hp 500000` (Setup and a+40), the seek loop's hops, the reads (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`), the kill by `.die` (1284162 hp, the boss's health is not the subject: the timed abilities are judged first), and the clean-up. "
    "The walk in, the pull, the swing and the fight are One's own, GM off; the melee hold walks him in from the stand and keeps him in reach, and the swing starts once, only within 9.9 yd. "
    "One alone: he is the whole threat list, so the tank is the web target and the Nerublings' target at once. Every read of his own auras selects him (`TargetUnit('player')`) and then the boss again. ",
    "THE STAND: the boss walks a 150-point loop (`creature_movement` 54112, 1135 yd, about 454 s at its walk of 2.5 yd/s) through 87 hostile spawns (crypt creatures, levels 53-58), and may be anywhere on it when the card starts. "
    "A spawn pulls a level 60 inside its reach: its wander radius plus 20 yd + its level - 60. The Setup hops to the boss, reads its live spot by `.gps` and picks, from the path's points embedded in the generator, the one 34 to 46 yd from it "
    "whose clearance is widest: the least, over the stand, four points of the straight way to the boss and the boss's next 70 yd of path (it walks on about 12 s from the read to `.gm off` and while One runs in, up to about 55 yd when it walks away from the stand; the pull and the fight happen there), of the distance to a hostile spawn less its reach. "
    "Only a clearance of 3 yd or more is taken; otherwise the loop hops and reads again every 4 s, up to 520 s (one loop and a margin). The offline count over the 150 path points: the boss's spots 66-76 qualify, "
    "about 30 s of every loop; elsewhere the path runs within reach of the crypts. GM stays on to the Fight's start, so the boss cannot pull One before the Fight's mark. "
    "A point of the boss's own path is open, walkable ground. The pull's forbid names any other attacker. ",
    "TIMES: every window is counted from the boss's own attack line `a` (the first update with a victim is that moment, `bno:114-115`), each C++ time T in a+T-1 .. a+T+1.5 (the explosion 9 s after the first spray, 8 s after the later ones, a+29 and a+52). "
    "The Lua reads (the emote, the health class, the auras) are timed from a Lua clock set by the client at the pull itself (PLAYER_REGEN_DISABLED: the boss's attack puts One in combat in the same call as its attack start, `Unit::Attack` then `SetInCombatWith`), so they sit on `a`; the wire wait stays the gate, and a clock stamped after it is the line `no a late`, forbidden. "
    "Two reads of the SHEET are one here: Poison Cloud's aura (a+30.5) and Corrosive Poison's (a+32) are read together at about a+32, because a read on himself takes about 3 s. ",
    "THE EMOTE is read by a Lua recorder on CHAT_MSG_RAID_BOSS_EMOTE (and the emote and yell events) for the word \"explodes\", counted in the windows by its time, and not by a chat forbid ending on a `.gps` probe: the recorder holds the line or not, so its silence is read. ",
    "SHEET POINTS NOT FOLLOWED: (1) the Pull and the Fight are one step, because a window counted from the boss's attack line cannot be read from a mark another step set (the harness cuts it at that step's end); "
    "(2) the Dies check is a step of its own, apart from the Kill step's volley and delay; "
    "(3) the Restore sends no `.god off` (the linter refuses it outside a card about One's death; god mode stays); "
    "(4) the second Shadow Shock is judged 7 to 13.5 s after the first by an anchor on the first line, and the count of four to six in a+14..a+62 carries the rest (a window cannot anchor on each next line). ",
    "KNOWN FAILS: none. The rows package R1 is applied and the card is green on both modes (C++ w2-20261121-095530, rows w1-20261121-095546), so no step carries an `expect_fail`; every step is judged on both modes. ",
    "MODULE DEFECTS (SHEET 8.2), the module fixes on the line and the rows copying them: item 1 (the web target is a raw `Unit*` kept across updates; a target that logs out in the 9 s leaves a dangling pointer) is crash-class and no card step can judge it: "
    "a logout in the window is not a player act One can perform on himself and keep playing; the fix keeps a guid and the rows copy it (REMEMBER_UNIT). "
    "Item 2 (the explode timer drifts after a missed target: an immune, dispelled or gone target is kept and re-checked every 8 s, so the next explosion comes 1 s after its spray) is met by no step: One alone is always the web target, alive under god mode, and the aura is on at the check, "
    "so the played path never misses; no step judges the fixed behaviour and the card is not red on any C++ world for it. Items 3-9 are notes: item 3 (the farthest pick has no victim exclusion, so alone the tank is webbed and killed every 24 s) "
    "is what the card sees and expects; item 4 (Poison Cloud placed at the boss) is what F10 reads; items 5-9 (the content gate, the Nerublings' 30 yd target rule, the unbraced DRRS `if`, the hard-coded emote text, the README's task token) are read by no step. ",
    "CLOSED DIFFERENCES: the SHEET's D4 (the respawn spread: three values 5, 6 and 7 days against the C++'s continuous 5 to 7 days), D5 (the web's 45 yd cap) and D8 (the Nerublings' first target) are fixed by the rows update 20261118780000; K2's window still holds the days 5d, 6d or 7d. ",
    "Not played (SHEET section 3): W3, F5 (the farthest pick among several players), F6 and F14 (the immune target and the missed explosion), F13, B1 (the content gate is unreachable at the lab's phase 4). About 4 to 11 min: 3.5 min of play and the wait for the boss's clear stretch.",
]

CARDS = []


class Card:
    def __init__(self, cid, group, title, steps, est, setup_why, header, expect_fail, party="One"):
        self.cid, self.group, self.title, self.steps, self.est = cid, group, title, steps, est
        self.setup_why, self.header, self.expect_fail, self.party = setup_why, header, expect_fail, party
        self.trash, self.trash_why = TRASH
        self.timeout = timeout_of(est)


def add(cid, group, title, steps, est, setup_why, header, expect_fail, party="One"):
    CARDS.append(Card(cid, group, title, steps, est, setup_why, header, expect_fail, party))


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Nerubian-Overseer/no_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Nerubian-Overseer/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append("# C++ run: i1 / i2 / w2, the world with mod-wboss-nerubian-overseer loaded. Rows run: i3 / w1, the world with the module not loaded.")
    L.append("# Plays like a player: the walk in, the pull, the swing and the fight; GM only for the setup (`.gm`, `.god`, `.go` to the place, the pool) and the reads")
    L.append("# (`.npc info`, `.npc aiinfo`, `.gps`, `.list auras`). Every other GM line is a FALLBACK, marked where it stands.")
    for ln in wrap_comment("# ", HEADER_WORLD):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append("trash = %s" % jstr(c.trash))
    L.append('trash_why = %s' % jstr(c.trash_why))
    L.append('setup_reason = %s' % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append("map = 0")
    L.append("instanced = false")
    L.append('module = "mod-wboss-nerubian-overseer"')
    L.append("exclusive_world = false")
    L.append("knobs = []")
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "no"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Nerubian-Overseer"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    L.append('  "modules/mod-wboss-nerubian-overseer/",')
    L.append("]")
    L.append('dungeon = "Nerubian-Overseer"')
    L.append("depends = [")
    for d in ["core:modules/mod-wboss-nerubian-overseer/", "core:sql/database_updates/world/20261118770000_world.sql", "core:sql/database_updates/world/20261118780000_world.sql", "core:sql/database_updates/world/20261118950000_world.sql", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append('party = ["%s"]' % c.party)
    L.append("group = false")
    L.append("")
    for st in c.steps:
        luaends = set(d.get("before") for d in st.checks if d.get("log") == "lua" and d.get("before"))
        acts2 = []
        for (d, cm) in st.actions:
            if "mark" in d and d["mark"] in luaends and acts2 and "lua" in acts2[-1][0]:
                acts2.append(({"wait": 1}, "margin: the chunk's line lands before the mark"))
            acts2.append((d, cm))
        st.actions = acts2
        L.append("[[step]]")
        L.append("name = %s" % jstr(st.name))
        L.append("card_text = %s" % jstr(st.text))
        if st.control:
            L.append("control = true")
        if st.timeout:
            L.append("timeout = %d" % st.timeout)
        L.append("actions = [")
        for (d, cm) in st.actions:
            line = "  %s," % tv(d)
            if cm:
                line += "   # " + cm
            L.append(line)
        L.append("]")
        if st.checks:
            L.append("checks = [")
            for d in st.checks:
                L.append("  %s," % tv(ordered(d)))
            L.append("]")
        L.append("")
    return "\n".join(L).rstrip("\n") + "\n"


def main():
    card_overseer()
    for c in CARDS:
        put(os.path.join(HERE, c.group, c.cid, "card.toml"), render(c))
    DIRTY.extend(FLOOR.finish())
    if CHECK_ONLY:
        if DIRTY:
            print("out of date:")
            for p in DIRTY:
                print("  " + p)
            sys.exit(1)
        print("up to date: %d cards" % len(CARDS))
    else:
        print("wrote %d cards%s" % (len(CARDS), (", changed " + str(len(DIRTY))) if DIRTY else ""))


if __name__ == "__main__":
    main()
