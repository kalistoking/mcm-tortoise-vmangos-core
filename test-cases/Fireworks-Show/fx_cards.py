import re
import math
import os
import sys


sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # .../test-cases
GENERATED_BY = "core:test-cases/Fireworks-Show/fx_cards.py"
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
    into the slot's name; no unit name here holds one, but the escape stays so a name never breaks the literal."""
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
    if mx is None and mn == 0:
        mx = 1000  # a recorded clause: `min = 0` needs a `max`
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


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
import lead_reset  # noqa: E402


def finish(setup, steps):
    """Setup step first; every later step starts with a mark sN and ends its checks with the console clause."""
    setup.actions = lead_reset.actions(lua, w) + setup.actions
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



# ==== the floor table: every literal teleport takes its z from the server's floor
sys.path.insert(0, os.path.join(ROOT, "_common"))
import floor as FL  # noqa: E402

FLOOR = FL.Floors(os.path.join(HERE, "fx_floor.tsv"), "test-cases/Fireworks-Show/fx_cards.py", check=CHECK_ONLY)

# ==== the module's data, read once from `git show fork/1181dev:modules/mod-event-fireworks-show/src/event_fireworks_show.cpp`
# (the seven position lists, x and y of each point, in the order of the source) and the 23 firework entries
LISTS = {
    'BootyBayPos': [(-14358.03, 515.058), (-14357.49, 490.8445), (-14355.49, 518.5656), (-14353.66, 485.8341), (-14376.54, 487.5282), (-14376.66, 516.6852), (-14382.42, 516.2576), (-14389.55, 485.7437), (-14376.76, 507.9842), (-14358.97, 502.0223), (-14370.77, 487.4859), (-14379.15, 507.237), (-14363.28, 506.7344), (-14374.43, 496.0701), (-14360.71, 493.6036), (-14354.37, 491.8791), (-14371.19, 505.8404), (-14356.57, 494.1887), (-14380.02, 506.3313), (-14389.84, 503.4612), (-14353.64, 485.4063), (-14359.63, 522.2571), (-14374.91, 491.508), (-14351.33, 506.1898), (-14378.1, 473.5608)],
    'StormwindPos': [(-8823.592, 470.316), (-8883.005, 590.1927), (-8919.692, 482.9097), (-8907.228, 551.7864), (-8979.651, 639.3976), (-8878.851, 583.1771), (-8937.466, 517.0521), (-8919.247, 562.2882), (-8866.37, 576.0504), (-8957.122, 517.7014), (-8957.857, 521.934), (-8851.988, 486.5625), (-8972.651, 531.0799), (-8986.207, 560.9792), (-8848.866, 488.8281), (-8946.897, 521.3976), (-8876.854, 593.6771), (-8828.743, 463.0382), (-8968.125, 525.1285), (-8952.893, 629.2743), (-8882.172, 574.4219), (-8980.363, 546.7934), (-8874.944, 575.5), (-8945.109, 496.3715), (-8953.094, 513.5521), (-8955.02, 623.7621), (-8977.524, 644.9097), (-8985.639, 653.9809), (-8985.639, 653.9809), (-8849.723, 624.1337), (-8938.404, 511.8854), (-8815.946, 571.0833), (-8968.125, 525.1285), (-8887.63, 582.0261), (-8962.538, 541.4132), (-8854.854, 503.4115), (-8810.004, 589.0504), (-8921.13, 570.2153), (-8957.076, 538.8073), (-8954.139, 507.5695), (-8817.174, 577.4948), (-8808.778, 582.6389), (-8898.136, 566.4236), (-8877.205, 598.0347), (-8815.911, 460.2049), (-8836.877, 574.1649), (-8883.005, 590.1927), (-8942.71, 561.3316), (-8949.616, 617.007), (-8939.357, 507.9288), (-8976.667, 558.6233), (-8871.924, 609.7327), (-8829.264, 551.5052), (-8859.802, 567.184), (-8864.504, 604.0816), (-8854.042, 616.0121), (-8839.778, 576.8004), (-8863.049, 497.7986), (-8951.743, 611.4948), (-8976.063, 535.0504), (-8937.466, 517.0521), (-8940.363, 490.4288), (-8838.177, 541.6476), (-8825.467, 450.7708), (-8878.851, 583.1771), (-8822.146, 557.2292), (-8953.243, 523.8958), (-8983.514, 659.493), (-8939.941, 499.6163), (-8925.567, 542.2158), (-8964.125, 634.6736), (-8930.696, 491.8021), (-8882.172, 574.4219), (-8943.316, 516.0191), (-8871.973, 589.2795), (-8883.328, 579.6736), (-8961.998, 640.1858), (-8912.467, 506.625), (-8843.524, 481.7865), (-8964.986, 535.2136), (-8833.341, 484.1042), (-8861.382, 574.7413), (-8973.627, 631.7726), (-8878.851, 583.1771), (-8842.842, 481.2031), (-8902.143, 527.5035), (-8956.248, 514.2257), (-8835.826, 488.0764), (-8961.319, 533.3333), (-8947.649, 516.0955), (-8949.186, 504.1337), (-8945.564, 511.5156), (-8969.266, 543.882), (-8874.156, 586.6302), (-8919.748, 552.2986), (-8971.5, 637.2847), (-8965.389, 525.8906), (-8885.1768, 584.675781), (-8880.427734, 576.678406), (-8873.7005, 570.2418), (-8888.692383, 571.265015), (-8870.9571, 575.9952), (-8875.3905, 582.87028), (-8887.0238, 594.304871), (-8887.0238, 594.3041), (-8874.3430, 584.368164), (-8856.23049, 573.789795), (-8881.462891, 592.391418), (-8871.443359, 582.234802), (-8884.809570, 576.020081), (-8871.830078, 585.984314), (-8871.830078, 585.984314), (-8875.578125, 563.403931), (-8896.128906, 584.406311), (-8873.742188, 599.873718), (-8885.817383, 586.529175), (-8872.734375, 573.338440)],
    'OrgrimmarPos': [(1609.075, -4383.707), (1469.648, -4371.285), (1391.792, -4371.), (1405.918, -4504.896), (1610.016, -4386.493), (1523.767, -4385.934), (1486.345, -4493.087), (1606.724, -4414.668), (1647.043, -4402.644), (1573.078, -4426.342), (1600.927, -4367.731), (1558.359, -4368.33), (1377.49, -4298.74), (1395.439, -4403.583), (1394.175, -4390.438), (1389.752, -4352.681), (1471.724, -4393.083), (1586.208, -4334.78), (1590.582, -4338.588), (1601.163, -4367.491), (1493.476, -4448.524), (1481.592, -4421.177), (1382.604, -4319.927), (1647.483, -4404.724), (1567.398, -4423.649), (1560.326, -4372.816), (1521.741, -4390.443), (1479.924, -4424.903), (1387.427, -4334.854), (1481.771, -4466.378), (1390.512, -4372.778), (1605.115, -4411.217), (1466.144, -4341.917), (1479.922, -4467.948), (1397.09, -4405.764), (1404.153, -4497.729), (1493.337, -4441.268), (1469.385, -4340.427), (1385.043, -4317.056), (1472.734, -4398.983), (1469.135, -4380.587), (1389.047, -4339.42), (1476.245, -4420.931), (1479.87, -4421.628), (1391.415, -4370.76), (1394.175, -4385.715), (1396.132, -4411.295), (1403.262, -4474.733), (1488.257, -4491.), (1467.707, -4361.327), (1375.649, -4366.401), (1389.922, -4375.253), (1392.398, -4379.628), (1394.943, -4388.257), (1481.833, -4466.399), (1469.816, -4366.597), (1379.802, -4309.967), (1388.002, -4353.233), (1378.589, -4296.118), (1470.207, -4395.868), (1406.467, -4511.327), (1395.04, -4390.569), (1480.908, -4422.219), (1486.033, -4493.719), (1403.845, -4488.743), (1494.733, -4446.885), (1481.875, -4428.431), (1384.299, -4332.253), (1468.939, -4346.42), (1393.356, -4478.347), (1384.672, -4449.229), (1486.5393, -4372.5333), (1489.1738, -4415.65091), (1501.63171, -4454.74668), (1518.3159, -4438.94873), (1511.754272, -4423.58203), (1508.1212, -4399.4312), (1515.1198, -4356.886719), (1553.78795, -4387.95084), (1549.74023, -4413.03227), (1528.63644, -4408.71850), (1532.7171, -4399.64944), (1509.3391, -4422.2905), (1501.4160, -4413.1782), (1499.258179, -4395.1628), (1485.33571, -4397.560547), (1495.2693, -4417.2910), (1498.65912, -4439.20613), (1523.45699, -4393.04395), (1536.62665, -4419.85963), (1497.2632, -4401.54637), (1497.9363, -4437.58008), (1493.26253, -4402.19919)],
    'IronForgePos': [(-5196.038, -858.4618), (-5195.734, -887.6441), (-5195.063, -762.2795), (-5164.59, -858.3264), (-5130.776, -791.1945), (-5127.663, -827.1771), (-5227.184, -754.8802), (-5197.655, -857.8889), (-5227.705, -859.0052), (-5227., -821.7795), (-5131.42, -791.9445), (-5223.59, -889.6302), (-5164.124, -825.3795), (-5196.168, -826.6163), (-5227.393, -757.1059), (-5192.556, -784.4583), (-5227.965, -792.184), (-5182.054, -782.283), (-5152.384, -819.2031), (-5220.162, -722.941), (-5218.438, -879.0486), (-5186.096, -846.5903), (-5182.972, -816.2309), (-5172.745, -854.6077), (-5126.936, -816.5712), (-5214.637, -850.4496), (-5156.693, -818.3021), (-5188.997, -876.8524), (-5216.222, -817.3351), (-5190.08, -758.6545), (-5156.724, -844.0851), (-5215.002, -754.8802), (-5137.646, -787.2882), (-5183.194, -817.217), (-5183.191, -848.6163), (-5215.972, -785.0452), (-5117.396, -791.4796), (-5153.132, -781.2309), (-5209.993, -710.1337), (-5172.809, -848.1094), (-5120.552, -812.3004), (-5142.92, -811.507), (-5208.391, -773.4583), (-5181.903, -779.1979), (-5208.097, -843.934), (-5118.309, -783.3246), (-5213.969, -715.6684), (-5211.384, -872.493), (-5215.563, -812.7205), (-5159.971, -819.0695), (-5243.21, -741.7934), (-5158.577, -784.243), (-5210.179, -809.2413), (-5182.26, -818.6476), (-5178.493, -870.8143), (-5206.622, -741.5938), (-5194.976, -759.9896)],
    'ThunderBluffPos': [(-1234.804, -19.72239), (-1244.442, -35.88308), (-1239.212, -11.25857), (-1217.165, -15.58898), (-1229.332, -6.54617), (-1227.353, -14.30225), (-1234.8, -14.12402), (-1246.791, -38.59223), (-1229.818, -6.788249), (-1223.867, -10.67551), (-1229.833, -6.403429), (-1239.199, -23.20622), (-1246.258, -37.36089), (-1223.363, -12.2462), (-1218.116, -16.37305), (-1239.709, -42.34294), (-1219.295, -12.87424), (-1251.241, -33.18164), (-1219.549, -12.32769), (-1251.181, -34.52919), (-1235.567, -15.02116), (-1241.148, -41.8049), (-1241.41, -23.09136), (-1235.885, -19.49116), (-1234.823, -13.99685), (-1220.117, -10.93815), (-1219.087, -6.230252), (-1235.053, -20.39225), (-1239.364, -22.23714), (-1245.448, -37.35639), (-1222.941, -10.68441), (-1238.765, -11.7156), (-1251.638, -34.5931), (-1229.332, -6.54617), (-1245.196, -37.02111), (-1235.227, -19.88525), (-1249.993, -35.97727), (-1238.741, -11.55127), (-1242.702, -23.95698), (-1223.998, -11.75629), (-1220.138, -16.90701), (-1239.351, -23.36654), (-1222.544, -11.58713), (-1234.379, -19.82167), (-1224.649, -16.73172), (-1219.856, -11.69358), (-1223.967, -8.415148), (-1252.266, -33.21897), (-1244.304, -41.49599), (-1245.102, -34.69542), (-1239.761, -41.99474), (-1219.803, -11.18414), (-1219.832, -12.19803), (-1236.825, -18.4617), (-1239.635, -11.55973), (-1233.765, -15.5765), (-1233.56, -15.80257), (-1240.617, -41.39486)],
    'UndercityPos': [(1850.231, 257.0156), (1863.302, 193.9063), (1851.997, 212.7726), (1862.474, 288.1528), (1851.906, 267.6267), (1868.905, 323.2587), (1849.677, 196.5052), (1870.382, 155.8438), (1863.309, 211.9219), (1849.877, 215.7413), (1864.762, 170.5399), (1839.986, 288.4306), (1875.91, 230.566), (1854.146, 238.7622), (1863.307, 264.4583), (1871.578, 266.8681), (1836.901, 185.5868), (1871.545, 191.2622), (1863.307, 211.816), (1841.543, 205.1754), (1843.304, 273.4757), (1870.818, 167.0938), (1840.653, 227.6319), (1863.299, 282.1806), (1875.688, 230.5278), (1872.264, 311.1458), (1871.248, 297.1684), (1863.293, 186.4896), (1838.384, 252.3264), (1886.804, 166.3976), (1863.363, 237.5417), (1863.307, 267.875), (1845.602, 299.4445), (1871.884, 217.2656), (1867.459, 240.2357), (1863.326, 298.4879), (1844.776, 287.776), (1842.595, 299.8854), (1843.754, 233.0833), (1865.563, 238.7674), (1863.302, 282.6076), (1850.063, 218.7344), (1852.528, 257.8333), (1870.385, 321.809), (1864.694, 167.474), (1846.231, 194.2656), (1876.434, 227.1129), (1839.993, 245.0399), (1864.042, 204.4774), (1875.594, 246.9271), (1850.892, 273.6059), (1863.3, 186.2188), (1851.578, 203.2604), (1863.307, 259.8038), (1877.592, 247.3872), (1850.288, 267.309)],
    'DarnassusPos': [(8578.888, 975.2604), (8574.236, 944.2083), (8517.067, 986.0851), (8553.734, 780.0504), (8537.763, 877.8924), (8572.691, 814.7379), (8572.691, 814.7379), (8494.191, 943.868), (8536.576, 873.7222), (8550.191, 850.7222), (8554.281, 875.8316), (8590.731, 846.9427), (8519.5, 949.7708), (8508.24, 838.3646), (8588.622, 912.0434), (8538.786, 820.7361), (8488.077, 983.2379), (8494.68, 911.783), (8556.297, 920.9479), (8571.629, 880.1511), (8544.278, 885.059), (8551.224, 947.6059), (8586.716, 913.4774), (8617.442, 917.658), (8519.375, 917.842), (8550.322, 910.9809), (8582.255, 848.0608), (8547.279, 964.1684), (8581.158, 881.2344), (8550.932, 817.2396), (8550.214, 787.1684), (8583.88, 948.4114), (8550.997, 848.8594), (8517.45, 879.5555), (8558.55, 838.934), (8617.526, 851.5955), (8579.229, 911.8906), (8581.771, 817.0295), (8514.054, 848.6059), (8570.65, 885.1719), (8576.803, 814.3611), (8697.891, 991.0841), (8547.403, 974.4879), (8553.929, 853.6476), (8507.603, 878.8854), (8570.95, 854.1406), (8560.618, 777.342), (8542.07, 852.0174), (8514.364, 940.0868), (8526.2, 848.8542), (8571.85, 913.1511), (8591.914, 901.6493), (8539.892, 914.3368), (8578.143, 948.3264), (8539.493, 887.2274), (8538.561, 951.6632), (8523.006, 907.7413), (8520.907, 813.0208), (8554.825, 813.0746)],
}

ENTRIES = [180703, 180704, 180707, 180708, 180720, 180721, 180722, 180723, 180724, 180725, 180726, 180727, 180728, 180729, 180730, 180731,
           180736, 180737, 180738, 180739, 180740, 180741, 180733]
SPEAKER = 180749
FW = ["go+ %d " % e for e in ENTRIES]          # a firework's create line on the wire
FWGONE = ["go- %d " % e for e in ENTRIES]      # and its delete line
CHEER = ["sound object %d at " % s for s in (8574, 8573, 8572, 8571)]
CHEER_ANY = "sound object 857"


def f32(v):
    import struct
    return struct.unpack("f", struct.pack("f", v))[0]


def at_texts(lst):
    """The wire prints a position to one decimal off the f32 (`(v * 10).round() / 10`): every point of the list as ` at X Y [`, with the other
    rounding of an axis added where the value lies within 0.06 of a rounding boundary (the client's float path is not the server's)."""
    out = []
    for (x, y) in lst:
        axes = []
        for v in (x, y):
            s = f32(float(v)) * 10.0
            lo = math.floor(s)
            cands = {lo, lo + 1} if abs(s - (lo + 0.5)) < 0.6 else {round(s)}
            cands = {c for c in cands if abs(c - s) < 0.56}
            axes.append(sorted("%.1f" % (c / 10.0) for c in cands))
        for a in axes[0]:
            for b in axes[1]:
                t = " at %s %s [" % (a, b)
                if t not in out:
                    out.append(t)
    return out


CITY_LIST = {"Stormwind": "StormwindPos", "Ironforge": "IronForgePos", "Rut'theran": "DarnassusPos", "Booty Bay": "BootyBayPos",
             "Orgrimmar": "OrgrimmarPos", "Thunder Bluff": "ThunderBluffPos", "Undercity": "UndercityPos"}

# the stands (map, x, y, z hint, what): the server's floor is read by FLOOR.go
STANDS = {
    "Stormwind": (0, -8858.2, 583.1, 94.47, "the Stormwind stand, 4 yd from the speaker 363878"),
    "Ironforge": (0, -5131.5, -841.9, 507.21, "the Ironforge stand, 4 yd from the speaker 368551"),
    "Rut'theran": (1, 8648.1, 856.6, 22.57, "the Rut'theran stand, 4 yd from the speaker 365320"),
    "Booty Bay": (0, -14367.0, 420.3, 17.5, "the Booty Bay stand, 4 yd from the speaker 374597 (the stand on its other side has no floor)"),
    "Orgrimmar": (1, 1436.9, -4418.6, 25.48, "the Orgrimmar stand, 4 yd from the speaker 372756"),
    "Thunder Bluff": (1, -1159.9, -32.2, 164.5, "the Thunder Bluff stand halfway between the speaker 370473 and its list, about 75 yd from each"),
    "Undercity": (0, 1897.3, 229.3, 55.6, "the Undercity stand, 4 yd from the speaker 364174 (the speakers stand in Tirisfal Glades)"),
}


# the Thunder Bluff speakers (guid, x, y, z of the world row): their zone (1638 or Mulgore 215) is open check 6.2
TB_SPEAKERS = [(370473, -1085.63, -43.57, 141.44), (370458, -1096.49, 104.14, 141.72)]


def hop(city):
    s = STANDS[city]
    return FLOOR.go(s[0], s[1], s[2], s[3], s[4])


def wait_for_mk(log, text, within, after=None, mk=None, c=None):
    d = {"log": log, "text": text, "within": within}
    if after:
        d["after"] = after
    if mk:
        d["mark"] = mk
    return A({"wait_for": d}, c)


def q(s):
    return "'" + s.replace(chr(92), chr(92) * 2).replace("'", chr(92) + "'") + "'"


# ==== the card's Lua: the watch frame (the `.event <id>` reply), the client clock (hour and minute only), the keeper
FX_LUA = (
    "trtEA = {} trtT0 = nil trtStops = '' trtN = 0 trtDirty = false trtF0 = nil trtB = nil trtPrev = nil trtPh = 'none' trtRs = nil trtHand = false trtA = nil "
    "function trtwatch() if not trtW then trtW = CreateFrame('Frame') trtW:RegisterEvent('CHAT_MSG_SYSTEM') "
    "trtW:SetScript('OnEvent', function() local m = tostring(arg1) local _, _, ev = string.find(m, 'Event (%d+): ') "
    "if ev then trtEA[tonumber(ev)] = (string.find(m, '[active]', 1, true) ~= nil) end "
    "local _, _, zn = string.find(m, ' Zone: (%d+) ') if zn then trtZ = tonumber(zn) end end) end return 'fx watch' end "
    # the zone of a spot: `.gps` on the lead standing there (the core's zone is the position's, so a speaker's spot gives the speaker's zone)
    "function trttbz() local f = (trtZ1 == 1638 or trtZ2 == 1638) and 'yes' or ((trtZ1 and trtZ2) and 'no' or 'unknown') "
    "return 'fx tbz fire=' .. f .. ' z1=' .. tostring(trtZ1) .. ' z2=' .. tostring(trtZ2) .. ' end' end "
    "function trtmin() local _, m = GetGameTime() return m end "
    "function trtin(a, b) local m = trtmin() return m >= a and m <= b end "
    "function trtgate(k) local m = trtmin() return 'fx ' .. k .. ' late=' .. ((m < 1 or m >= 8) and 'yes' or 'no') .. ' m=' .. m .. ' end' end "
    # the keeper: every poll reads `.event 6`; a stop the core's pass made is recorded (seconds from the last start) and the event started again
    "function trtkeep() if trtT0 and trtEA[6] == false then trtN = trtN + 1 trtStops = trtStops .. string.format('%.0f ', GetTime() - trtT0) "
    "SendChatMessage('.event start 6', 'SAY') trtT0 = GetTime() trtEA[6] = true end SendChatMessage('.event 6', 'SAY') end "
    "function trtfor(secs) if not trtF0 then trtF0 = GetTime() end if GetTime() - trtF0 >= secs then trtF0 = nil return true end trtkeep() return false end "
    "function trtrec() return 'fx stops n=' .. trtN .. ' dts=' .. trtStops .. 'end' end "
    # the minute change 6 -> 7 (a boundary seen to half a second); a first look at 7 or later is a late start (no boundary)
    "function trtb7() local m = trtmin() if m >= 8 or (m == 7 and trtPrev == nil) then trtB = nil return true end "
    "if m == 7 and trtPrev == 6 then trtB = GetTime() return true end trtPrev = m return false end "
    "function trtb7r() return 'fx b7 ok=' .. (trtB and 'yes' or 'no') .. ' end' end "
    "function trtph(k) if trtB then local d = GetTime() - trtB if trtPh == 'none' then trtPh = (d > 90) and 'odd' or 'even' end "
    "return 'fx ' .. k .. ' ' .. trtPh .. ' dt=' .. string.format('%.0f', d) .. ' end' end return 'fx ' .. k .. ' none end' end "
    # the Stop's clock: seconds since the pass's `go-` (trtA is set right after the `wait_for` that sees it)
    "function trtat(s) return trtA ~= nil and GetTime() - trtA >= s end "
    "function trtdirt() trtDirty = (trtEA[6] or trtEA[34] or trtEA[38] or trtEA[41] or trtEA[42] or trtEA[39]) and true or false "
    "return 'fx dirty=' .. (trtDirty and 'yes' or 'no') .. ' end' end ")

# a card on the decision clock reads its minute from the `Decision clock:` line (tgnow of LUA_TG_DC, synced by `.server info`), not from the client
FX_LUA_DC = FX_LUA.replace("function trtmin() local _, m = GetGameTime() return m end ", "function trtmin() return math.floor(math.mod(tgnow(), 3600) / 60) end ")
assert FX_LUA_DC != FX_LUA

SELF = lua("TargetUnit('player') return 'self'", "the GM command names the lead: `.gps` and `.event <id>` take the server's selection")
GPS = "FALLBACK, a GM read: its reply lands in chat inside the window, so the silence there is read, not assumed"
GM_OFF = [say(".gm off", "the lead is a player from here on: a GM sees what a player does not (SHEET 4), so every hop and every reading is a player's"), w(2)]


def gps_probe(mk):
    """A chat forbid needs a chat line inside its window: a `.gps` read before the window's end mark puts one there."""
    return [SELF, w(0.5), say(".gps", GPS), w(2), mark(mk)]


def info_read(tag, ev):
    return [mark(tag), say(".event %d" % ev, "FALLBACK, a GM read: the event as the server holds it"), w(1.5), mark(tag + "e")]


def info_pre(tag, ev, why):
    return [E("Event %d: " % ev, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="G2: `.event %d` answers (the premise: the event is known)" % ev),
            F(" [active]", "chat", after=tag, before=tag + "e", premise=True, quote=why)]


def info_off(tag, ev, quote):
    """The event is not active after a stop: the reply is a premise, the ` [active]` a claim."""
    return [E("Event %d: " % ev, "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="G2: `.event %d` answers (the premise: the event is known)" % ev),
            F(" [active]", "chat", after=tag, before=tag + "e", quote=quote)]


# ==== the clauses of one city's reading window
def city_checks(city, gmark, rmark, first, t4, why_late):
    """`gmark` opens the arrival (the hop; the start for the first city), `rmark` / `rmark + "e"` is the 20 s reading window."""
    lst = LISTS[CITY_LIST[city]]
    texts = at_texts(lst)
    e = rmark + "e"
    k = "k" + rmark[2:]
    n_fw = t4
    c = [E("fx %s late=no" % k, "lua", after=rmark, before=e, mn=1, premise=True,
           quote="the clock: the reading window opens at the decision clock's minute 1-7 (the show's minutes are 0-9); a later city is cannot-judge, " + why_late),
         E("go+ %d" % SPEAKER, "wire", after=gmark, before=e, mn=1,
           quote="S1: a speaker go_cheer_speaker %d is streamed to the lead in %s (the event is on)" % (SPEAKER, city)),
         E(FW[0], "wire", any_=FW[1:], after=rmark, before=e, mn=n_fw,
           quote=("T4: 8 or more fireworks created by the speakers within 20 s (each speaker fires again in 1-2 s; the gaps are not read per speaker, the wire has no speaker guid on the create)"
                  if n_fw >= 8 else
                  "F3: at least one firework is created in %s in 20 s (the clause below reads where; the count is recorded)" % city) if n_fw else
           "T4 (recorded, never judged): the fireworks created in %s in 20 s" % city),
         E(FWGONE[0], "wire", any_=FWGONE[1:], after=rmark, before=e, mn=(6 if n_fw >= 8 else (1 if n_fw else 0)),
           quote=("F6: each firework is deleted at once: its `go-` follows its `go+` (read as a count of the `go-` lines, not per guid; D4: the C++ deletes in the same tick, the rows after about 1 s until the core request FX-C3 lands)"
                  if n_fw else "F6 (recorded): the firework deletes in %s" % city)),
         F(FW[0], "wire", any_=FW[1:], without=texts, after=rmark, before=e,
           quote="F3, F4: no firework is created off %s's own list (the position of each `go+` is a point of the list, one decimal; a point of another list is red)" % city),
         F("go+ 1807", "wire", without=FW + ["go+ %d " % SPEAKER], after=rmark, before=e,
           quote="F1: every `go+ 1807..` is one of the 23 firework entries or the speaker 180749 (the entry is uniform over the 23; the spread is recorded)"),
         E("fx stops n=", "lua", after=rmark, before=e, mn=1,
           quote="G3, G10 (recorded): the stops the core's pass made in this window, seconds from the last start; the keeper started the event again")]
    return c


def reading(rmark, k, extra=()):
    """The 20 s reading window: the late gate, the keeper (a stop by the core's pass is recorded and undone), the record."""
    return [mark(rmark), lua("return trtgate(%s)" % q(k), "the clock gate: the decision clock's minute 1-7, else the city is cannot-judge")] + list(extra) + [
            until("return trtfor(20)", every=2, mx=30, c="20 s: the keeper reads `.event 6` every 2 s and starts the event again if the core's pass stopped it (G3, G10)"),
            lua("return trtrec()", "recorded: the passes that stopped the event"), mark(rmark + "e")]


class Card:
    def __init__(self, cid, group, lead, title, steps, est, setup_why, header, expect_fail, covers):
        self.cid, self.group, self.lead, self.title, self.steps, self.est = cid, group, lead, title, steps, est
        self.setup_why, self.header, self.expect_fail = setup_why, header, expect_fail
        self.covers = covers
        self.timeout = timeout_of(est)


EVS = (6, 34, 38, 41, 42, 39)
EST_SHOW, EST_HORDE = 600, 330


def dc_gate(k, lo, hi, why):
    """The decision clock's gate: the shift landed (a premise; outside the window the card cannot judge, never red)."""
    a = [mark(k), lua("return tgwin('%s', %d, %d)" % (k, lo, hi), "the clock gate: the decision clock reads %s" % why), w(1), mark(k + "e")]
    c = [E("fx %s clk=ok" % k, "lua", after=k, before=k + "e", mn=1, premise=True,
           quote="the decision clock reads %s (the shift landed); otherwise the card cannot judge, never red" % why)]
    return a, c


def setup_step(first_city, horde, shift_to, gate, align=None):
    """The card runs on the decision clock: its offset 0 as a premise, then set to shift_to (h, m), read again and gated by gate (lo, hi, words).
    align: the shift waits for a real second 0-align first (the offset is whole minutes, the seconds stay real), so it lands early in its minute."""
    a = [mark("s0")] + [say(".gm on"), w(1), say(".gm visible on", "FALLBACK, setup: One is visible (the lab account logs in GM-invisible, and `.gm off` keeps that): a unit sees, pulls and touches One as any player"), w(0.5)] + [
        lua(FX_LUA_DC, "the card's Lua: the watch frame, the decision clock, the keeper (a stop by the core's pass is recorded and undone), the phase"),
        lua(LUA_TG_DC, "the decision clock's helpers: `.server info`'s `Decision clock:` line to the second, the shift (`.debug clock offset`), the gate"),
        lua("return trtwatch()", "the `.event <id>` reply record is armed"), SELF, w(0.5), mark("ai", "the lab proof is the mark alone: the card has no creature, so no `.npc aiinfo` and no knob line (`lab = false`)"),
        say(".god on", "FALLBACK, setup: god mode on in every card"), w(1)] + GM_OFF
    chk = []
    if horde:
        # S7 (recorded): the zone of the two Thunder Bluff speakers, read where they stand; the Thunder Bluff step judges by it
        for n, (gid, x, y, z) in enumerate(TB_SPEAKERS, 1):
            a += [mark("tz%d" % n), say(FLOOR.go(1, x, y, z, "the spot of the Thunder Bluff speaker %d (its zone is read there)" % gid),
                                        "FALLBACK, setup: the hop to the speaker %d's spot" % gid), w(8),
                  SELF, w(0.5), lua("trtZ = nil return 'fx gps'"), say(".gps", GPS), w(2.5),
                  lua("trtZ%d = trtZ return 'fx tz%d zone=' .. tostring(trtZ) .. ' end'" % (n, n), "recorded: the zone the core gives the spot"), mark("tz%de" % n)]
            chk.append(E("fx tz%d zone=" % n, "lua", after="tz%d" % n, before="tz%de" % n, mn=1,
                         quote="S7 (recorded): the zone of the Thunder Bluff speaker %d's spot (`.gps` reads the lead's zone, and the core's zone is the position's: open check 6.2)" % gid))
        a += [lua("return trttbz()", "recorded: Thunder Bluff fires when a speaker stands in zone 1638; in Mulgore (215) it fires nothing (item 6, F8)"), w(1)]
    a += [mark("g0"), say(hop(first_city), "FALLBACK, setup: the hop to the stand as a player (the floor is the server's, fx_floor.tsv)"), w(14), mark("g0e")]
    for ev in EVS:
        a += info_read("v%d" % ev, ev)
        why = ("G2: the event %d is not active before the card (a parent 34 / 38 / 41 / 42 starts event 6 by itself and 39 is another test's: a dirty world, "
               "cannot judge, and the Restore leaves event 6 alone)" % ev)
        if ev == 6:
            chk.append(E("Event 6: ", "chat", after="v6", before="v6e", mn=1, premise=True, quote="G2: `.event 6` answers (the premise: the event is known)"))
        else:
            chk += info_pre("v%d" % ev, ev, why)
    # a show left on by an aborted run (no parent, no 39) is stopped here; a parent's show is a dirty world
    a += [mark("lx"), lua("local s = trtEA[6] and not (trtEA[34] or trtEA[38] or trtEA[41] or trtEA[42] or trtEA[39]) "
                          "if s then SendChatMessage('.event stop 6', 'SAY') end return 'fx left6=' .. (s and 'yes' or 'no') .. ' end'",
                          "FALLBACK, setup: a show an aborted run left on is stopped (the speakers leave with it)"), w(3.5)]
    a += info_read("v6b", 6)
    chk += info_pre("v6b", 6, "G2: event 6 is not active before the card (read after the leftover stop; a show a parent keeps on is a dirty world: cannot judge, the Restore leaves event 6 alone)")
    a += [lua("return trtdirt()", "recorded: a world with any of the events 6, 34, 38, 41, 42, 39 active is dirty; the Restore then leaves event 6 alone")]
    a += [lua("return 'fx z0'", "a line in the world for the window's mark"), mark("z0"), w(3), mark("z0e")]
    chk.append(F("go+ %d" % SPEAKER, "wire", after="g0", before="z0e", premise=True, when=["fx left6=no"], when_log="lua",
                 quote="S1: no speaker is streamed to the lead, a player, at the stand before the card starts the event (the event is off: premise; the speakers stay unspawned)"))
    chk.append(E("go- %d" % SPEAKER, "wire", after="lx", before="z0e", mn=1, when=["fx left6=yes"], when_log="lua",
                 quote="S2: the leftover show's stop takes its speakers away"))
    chk.append(F("go+ %d" % SPEAKER, "wire", after="z0", before="z0e", premise=True,
                 quote="S1: no speaker is streamed in the 3 s before the card starts (premise)"))
    # the decision clock to the card's hour: its offset 0 (no card left one), shifted, read again, gated
    sa, sc = tg_sync("dv", "the Setup's sync", dc=True, off0=True)
    if align is not None:
        xa, xc = tg_sync("dv1", "the sync right before the shift (the shift takes one under 5 s old)", dc=True)
        sa += [until("return math.mod(tgnow(), 60) <= %d" % align, every=1, mx=65,
                     c="a real second 0-%d, so the shift lands early in its minute (the seconds stay real; at most a minute)" % align)] + xa
        sc += xc
    ka, kc = tg_shift("dsh", shift_to[0], shift_to[1], "the card's own hour, whatever the real one")
    la, lc = tg_sync("dv2", "the sync after the shift", dc=True)
    ga, gc = dc_gate("dck", gate[0], gate[1], gate[2])
    a += sa + ka + la + ga
    chk += sc + kc + lc + gc
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return a, chk


# ==== the cards
def alliance_card():
    lead = "One"
    # the decision clock: the Off-minute at 20:10 (the first minute after the show's minutes 0-9), the Tour from 21:01, the Show at 21:07, the stop cheer at 21:09:58
    a, chk = setup_step("Stormwind", False, shift_to=(20, 10), gate=(hms(20, 10), hms(20, 11, 10), "20:10:00-20:11:10"))
    setup = Step("Setup", "Setup: god mode, the hop to the Stormwind stand, the events 6, 34, 38, 41, 42 and 39 not active, no speaker, then the decision clock set to 20:10",
                 a, chk, control=True, timeout=300, ferr=False)
    steps = []

    # --- Off-minute
    a = [SELF, w(0.5), lua("trtT0 = GetTime() trtEA[6] = true return 'fx t0'", "the keeper's clock"),
         mark("o"), say(".event start 6", "FALLBACK, a GM act: the event is started by hand (its own window cannot start it)"), w(1),
         lua("return trtgate('c1')", "recorded: the decision clock's minute at the start (10 or 11 is expected)"),
         w(2), mark("o1"),
         until("return trtfor(30)", every=2, mx=40, c="30 s of the off-minute show: the keeper reads `.event 6` and starts the event again if the core's pass stopped it"),
         lua("trtkeep() return 'fx keep'", "a fresh read right before the stop"), w(1.5),
         lua("trtkeep() return 'fx keep'", "the keeper starts the event again if a pass stopped it in the last seconds (else the stop below finds it off)"), w(1),
         mark("o2"), say(".event stop 6", "FALLBACK, a GM act: the event stops (the card started it)"), w(3.5), mark("oe")]
    a += info_read("i6", 6) + info_read("i39", 39) + gps_probe("gp1")
    chk = [E("event started 6", "chat", after="o", within=3, mn=1, quote="G7: `.event start 6` is answered \"event started 6\""),
           E("go+ %d" % SPEAKER, "wire", after="o", within=3, mn=1, quote="S1: a speaker go_cheer_speaker %d is streamed within 3 s of `.event start 6`" % SPEAKER),
           F(FW[0], "wire", any_=FW[1:], after="o1", before="o2",
             quote="T1: minutes 10-59: event 6 is active but no firework is created for 30 s (the module fires only in minutes 0-9; sampled at the decision clock's 20:10-20:11, the first minute after the show's minutes)"),
           E("event stopped 6", "chat", after="o2", within=3, mn=1, quote="G7: `.event stop 6` is answered \"event stopped 6\""),
           E("go- %d" % SPEAKER, "wire", after="o2", within=3, mn=1, quote="S2: the speakers leave within 3 s of `.event stop 6`")]
    chk += info_off("i6", 6, "G11: `.event 6` after the stop says not active")
    chk += info_off("i39", 39, "G6: `.event 39` is not active (the show's event does not start it)")
    steps.append(Step("Off-minute", "Off-minute: the show started at the decision clock's 20:10 makes no firework in 30 s, and the stop takes the speakers away",
                      a, chk, timeout=200))

    # --- the four cities: the decision clock jumps over 20:11-20:59 (nothing is read there) to 21:00, the start at 21:01:05
    xa, xc = tg_sync("yt0", "the sync before the seconds' wait", dc=True)
    ya, yc = tg_sync("yt", "the sync right before the jump", dc=True)
    ka, kc = tg_shift("st", 21, 1, "over 20:11-21:00 (nothing is read there) to the show's minute 1, early in the minute so the 21:02 pass is about a minute away")
    la, lc = tg_sync("yt2", "the sync after the jump", dc=True)
    ga, gc = dc_gate("stg", hms(21, 1), hms(21, 1, 25), "21:01:00-21:01:25")
    a = xa + [until("return math.mod(tgnow(), 60) <= 12", every=1, mx=65, c="a real second 0-12, so the jump lands early in the decision clock's 21:01 (the seconds stay real; at most a minute)")] + ya + ka + la + ga + [
         SELF, w(0.5), lua("trtT0 = GetTime() trtEA[6] = true return 'fx t0'", "the keeper's clock"),
         mark("t"), say(".event start 6", "FALLBACK, a GM act: the event is started by hand (its own window cannot start it)"), w(1.5)]
    a += reading("tc1", "k1")
    chk = xc + yc + kc + lc + gc + city_checks("Stormwind", "t", "tc1", True, 8, "the show would be past its minutes")
    chk += [E("event started 6", "chat", after="t", within=3, mn=1, quote="G7: `.event start 6` is answered \"event started 6\""),
            E(FW[0], "wire", any_=FW[1:], anchor="go+ %d" % SPEAKER, after="t", plus=0.5, within=3, mn=1,
              quote="T2: minutes 0-9, the first firework 0.5-3.5 s after the first speaker (the module's FIRE at 1 s after its start, the rows' opening 1 s after the speaker's first update, and slack)"),
            E(CHEER[0], "wire", any_=CHEER[1:], anchor="go+ %d" % SPEAKER, after="t", plus=0.5, within=3, mn=1,
              quote="T2, T3, C1, C2: the opening cheer 0.5-3.5 s after the first speaker, with the first firework (the module's CHEER at 1 s after a start at any second before hh:09:58: item 1 fixed)")]
    steps.append(Step("Stormwind", "Stormwind: the decision clock jumps to 21:01; the start early in the minute, the speaker, the opening cheer and the first firework in 0.5-3.5 s, then 20 s of fireworks on Stormwind's own list",
                      a, chk, timeout=250))
    for n, city, wt in ((2, "Ironforge", 8), (3, "Rut'theran", 14), (4, "Booty Bay", 14)):
        a = [lua("trtkeep() return 'fx keep'", "the keeper: an event the core's pass stopped is started again before the hop"), w(1.5),
             lua("trtkeep() return 'fx keep'"), w(1.5),
             mark("g%d" % n), say(hop(city), "FALLBACK, a GM act: the hop to the %s stand, the lead a player (the floor is the server's)" % city), w(wt)]
        a += reading("tc%d" % n, "k%d" % n)
        chk = city_checks(city, "g%d" % n, "tc%d" % n, False, 1, "the show would be past its minutes")
        steps.append(Step(city, "%s: the speaker and the fireworks on its own list" % city, a, chk, timeout=140))

    # --- Show: the decision clock jumps from the end of the Tour (about 21:04) to 21:06; the Show's start at 21:07:05
    xa, xc = tg_sync("yw0", "the sync before the seconds' wait", dc=True)
    ya, yc = tg_sync("yw", "the sync right before the jump to minute 7", dc=True)
    ka, kc = tg_shift("sw", 21, 7, "over the rest of the Tour's minutes (nothing is read there; the shift's own pass may stop the Tour's show, which the Show stops anyway)")
    la, lc = tg_sync("yw2", "the sync after the jump", dc=True)
    ga, gc = dc_gate("dsg", hms(21, 7, 5), hms(21, 7, 35), "21:07:05-21:07:35")
    a = xa + [until("local s = math.mod(tgnow(), 60) return s >= 5 and s <= 18", every=1, mx=65,
                    c="a real second 5-18: the jump lands at 21:07:1x-2x, so the Show stands about 25-40 s before the 21:08 pass (the seconds stay real; at most a minute)")] + ya + ka + la + ga
    a += [SELF, w(0.5), lua("trtEA[6] = nil return 'fx sh arm'"), mark("sq"), say(".event 6", "FALLBACK, a GM read: is the event still on from the Tour"), w(1.5),
          lua("if trtEA[6] then SendChatMessage('.event stop 6', 'SAY') end return 'fx sh stop'", "FALLBACK, a GM act: the Tour's show is stopped so the start below is the Show's own"), w(3.5)]
    a += [mark("sh"), say(".event start 6", "FALLBACK, a GM act: the Show's start (the decision clock's minute 7)"), w(1),
          lua("trtT0 = GetTime() trtEA[6] = true return 'fx t0'"), w(6), mark("she")]
    chk = xc + yc + kc + lc + gc + [
           E("event started 6", "chat", after="sh", within=3, mn=1, quote="G7: `.event start 6` is answered \"event started 6\""),
           E("go+ %d" % SPEAKER, "wire", after="sh", within=3, mn=1, quote="S1: the speaker is streamed within 3 s of the start"),
           E(FW[0], "wire", any_=FW[1:], anchor="go+ %d" % SPEAKER, after="sh", plus=0.5, within=3, mn=1,
             quote="T2: the first firework 0.5-3.5 s after the speaker's create (the module's FIRE at 1 s after its start, the rows' opening 1 s after the speaker's first update, and slack)"),
           E(CHEER[0], "wire", any_=CHEER[1:], anchor="go+ %d" % SPEAKER, after="sh", plus=0.5, within=3, mn=1,
             quote="T2, T3, C1, C2: the opening cheer 0.5-3.5 s after the speaker's create, with the first firework (item 1 fixed)")]
    steps.append(Step("Show", "Show: the decision clock jumps to 21:07; the event is started again, the speaker, the opening cheer and the first firework in 0.5-3.5 s", a, chk, timeout=250))

    # --- Stop: the passes come every minute (second :01-:03); the 21:08 pass stops the Show, the decision clock jumps to 21:09,
    # the restart there stands through 21:09:58 (the stop cheer) and the 21:10 pass takes it
    def passrec(k):
        return lua("return 'fx pass %s at ' .. tgclk()" % k, "recorded: the decision clock at the pass's `go-` (G10)")
    a = [mark("r"), wait_for_mk("wire", "go- %d" % SPEAKER, 135, after="r", mk="a",
                                c="the core's pass stops the show (G3): the speakers leave; this line is the anchor a (the 21:08 pass, at :01-:03 of the minute)"),
         passrec("a"), w(3), lua("return 'fx q'", "a line in the world for the window's mark"), mark("q"), w(10), mark("qe")]
    a += info_read("j6", 6) + info_read("j39", 39)
    ya, yc = tg_sync("yp", "the sync before the jump to minute 9", dc=True)
    ka, kc = tg_shift("sp", 21, 9, "from right after the 21:08 pass over the rest of minute 8 (no claim there): the show started in minute 9 stands through hh:09:58")
    la, lc = tg_sync("yp2", "the sync after the jump", dc=True)
    ga, gc = dc_gate("spg", hms(21, 9), hms(21, 9, 44), "21:09:00-21:09:44")
    a += ya + ka + la + ga + [
          mark("rt"), say(".event start 6", "FALLBACK, a GM act: the show is started again in minute 9, so it stands through hh:09:58 (the stop cheer)"), w(1),
          lua("trtT0 = GetTime() trtEA[6] = true return 'fx t0'"), w(4), lua("return 'fx rt2'", "a line in the world for the window's mark (the restart's opening cheer is before it)"), mark("rt2"),
          until("return tgat(%d)" % hms(21, 9, 52), every=1, mx=60, mk="c9", c="the decision clock's 21:09:52: the stop cheer's window opens (the cheer comes at hh:09:58)"),
          wait_for_mk("wire", "go- %d" % SPEAKER, 80, after="rt", mk="a2",
                      c="the 21:10 pass stops the show again: the speakers leave; this line closes the cheer's and the forbid's windows"),
          passrec("a2"), w(8)]
    a += info_read("k6", 6) + info_read("k39", 39) + gps_probe("gp2")
    chk = [E("go- %d" % SPEAKER, "wire", after="r", before="q", mn=1, quote="G3: the core's pass stops event 6 by itself within 135 s (the speakers leave; S2)"),
           E(FW[0], "wire", any_=FW[1:], after="r", within=18, mn=4,
             quote="T4: the show goes on before the pass: 4 or more fireworks in 18 s"),
           F(FW[0], "wire", any_=FW[1:] + ["go+ %d " % SPEAKER], after="q", before="qe",
             quote="G3, S2: after the stop no speaker and no firework is streamed for 10 s"),
           E("event started 6", "chat", after="rt", within=3, mn=1, quote="G7: `.event start 6` is answered \"event started 6\""),
           E("go+ %d" % SPEAKER, "wire", after="rt", before="rt2", mn=1, quote="S1: the speakers are back after the restart"),
           E(CHEER[0], "wire", any_=CHEER[1:], after="c9", before="a2", mn=1,
             quote="C1, C2, C3, T5: the stop cheer comes between the decision clock's 21:09:52 and the 21:10 pass (one of the four sounds 8571-8574; the sound line names the object by entry or guid, so the text is the sound id): "
                   "the first fire at or after hh:09:58 cheers before the 21:10 pass takes the speakers; the restart's opening cheer (in its first 4 s, before 21:09:50) is outside"),
           F(FW[0], "wire", any_=FW[1:], anchor=CHEER_ANY, after="rt2", plus=0.5, before="a2",
             quote="T5: after the stop cheer no firework is created while the speakers stand (the module's stop ends its fires; the stop cheer is the first cheer after the restart's opening one)")]
    chk += yc + kc + lc + gc
    chk += info_off("j6", 6, "G11: `.event 6` after the pass says not active")
    chk += info_off("j39", 39, "G6: `.event 39` is not active")
    chk += info_off("k6", 6, "G11: `.event 6` after the 21:10 pass says not active")
    chk += info_off("k39", 39, "G6: `.event 39` is not active")
    steps.append(Step("Stop", "Stop: the core's 21:08 pass stops the show, the speakers leave; the decision clock jumps to 21:09, the show is started again, the stop cheer at hh:09:58-10:00 and the 21:10 pass", a, chk, timeout=360))

    steps.append(restore_step())
    steps.append(tg_clear_step())
    c = Card("fx-show", "Alliance", lead, "Fireworks Show: the off-minute, Stormwind, Ironforge, Rut'theran, Booty Bay, the stop cheer", [setup] + steps, EST_SHOW,
             "the show needs the lead, a player, at the Stormwind stand with the events off, and the decision clock set to the card's minutes",
             header_show(), {}, COVERS)
    c.header_world = HEADER_WORLD_DC
    c.runline = RUNLINE_DC
    return c


def restore_step():
    """The Restore: the event is stopped if the card left it on (and it was not on before: the dirty world stays), read again, stopped once more if it stuck."""
    a = [SELF, w(0.5), lua("trtEA[6] = nil return 'fx rs arm'"), mark("r0"), say(".event 6", "FALLBACK, a GM read: is the show still on"), w(1.5),
         lua("trtRs = (not trtDirty) and trtEA[6] return 'fx rs dirty=' .. (trtDirty and 'yes' or 'no') .. ' act=' .. (trtRs and 'yes' or 'no') .. ' end'",
             "recorded: a dirty world is left alone; the show still on is stopped")]
    chk = [E("fx rs dirty=", "lua", after="r0", before="r0e", mn=1, quote="the Restore knew whether the world was clean and the show on (a dirty world is left as found)")]
    a += [lua("trtHand = false local r = 'idle' if trtRs and trtEA[6] then SendChatMessage('.event stop 6', 'SAY') trtHand = true r = 'hand' elseif trtRs then r = 'pass' end "
              "return 'fx rs ' .. r .. '=yes end'",
              "FALLBACK, a GM act: the show is stopped by hand if it is still on (hand), else the core's pass had stopped it (pass), else it was not on (idle)"), w(3.5), mark("r0e")]
    a += [lua("trtEA[6] = nil return 'fx rs arm2'"), mark("r1"), say(".event 6", "FALLBACK, a GM read: the stop stuck?"), w(1.5),
          lua("local again = trtRs and trtEA[6] if again then SendChatMessage('.event stop 6', 'SAY') end return 'fx rs again=' .. (again and 'yes' or 'no') .. ' end'",
              "FALLBACK, a GM act: a stop that did not stick (core note 1) is sent once more"), w(3.5), mark("r1e")]
    a += [lua("trtEA[6] = nil return 'fx rs arm3'"), mark("r2"),
          lua("return 'fx rs fin dirty=' .. (trtDirty and 'yes' or 'no') .. ' end'"), say(".event 6", "FALLBACK, a GM read: the show is off"), w(1.5), mark("r2e"),
          mark("rq"), lua("return 'fx rs q dirty=' .. (trtDirty and 'yes' or 'no') .. ' end'"), w(10), mark("rqe")]
    chk += [E("Event 6: ", "chat", after="r2", before="r2e", mn=1, premise=True, quote="G2: `.event 6` answers"),
            F(" [active]", "chat", after="r2", before="r2e", when=["fx rs fin dirty=no"], when_log="lua",
              quote="G11: the Restore leaves event 6 stopped (a dirty world is left as found: the clause is n/a there)"),
            F("go+ %d" % SPEAKER, "wire", any_=FW, after="rq", before="rqe", when=["fx rs q dirty=no"], when_log="lua",
              quote="S2: no speaker and no firework is streamed for 10 s after the Restore")]
    chk += [E("go- %d" % SPEAKER, "wire", after="r0", before="r0e", when=["fx rs hand=yes"], when_log="lua",
              quote="S2: a stop by hand (only when the show was still on) takes the speakers away")]
    return Step("Restore", "Restore: the show stopped if it was left on, read again, no speaker and no firework for 10 s", a, chk, timeout=120)


def horde_card():
    lead = "Orko"
    # the decision clock: set to 21:01 in the Setup (early in the minute), the Tour at once, the Restore stops the show by hand
    a, chk = setup_step("Orgrimmar", True, shift_to=(21, 1), gate=(hms(21, 1), hms(21, 1, 25), "21:01:00-21:01:25"), align=12)
    setup = Step("Setup", "Setup: god mode, the zone of the two Thunder Bluff speakers' spots, the hop to the Orgrimmar stand, the events 6, 34, 38, 41, 42 and 39 not active, no speaker, then the decision clock set to 21:01",
                 a, chk, control=True, timeout=300, ferr=False)
    steps = []
    a = [SELF, w(0.5), lua("trtT0 = GetTime() trtEA[6] = true return 'fx t0'", "the keeper's clock"),
         mark("t"), say(".event start 6", "FALLBACK, a GM act: the event is started by hand (its own window cannot start it)"), w(1.5)]
    a += reading("tc1", "k1")
    chk = city_checks("Orgrimmar", "t", "tc1", True, 8, "the show would be past its minutes")
    chk += [E("event started 6", "chat", after="t", within=3, mn=1, quote="G7: `.event start 6` is answered \"event started 6\""),
            E(FW[0], "wire", any_=FW[1:], anchor="go+ %d" % SPEAKER, after="t", plus=0.5, within=3, mn=1,
              quote="T2: minutes 0-9, the first firework 0.5-3.5 s after the first speaker (the module's FIRE at 1 s after its start, the rows' opening 1 s after the speaker's first update, and slack)"),
            E(CHEER[0], "wire", any_=CHEER[1:], anchor="go+ %d" % SPEAKER, after="t", plus=0.5, within=3, mn=1,
              quote="T2, T3, C1, C2: the opening cheer 0.5-3.5 s after the first speaker, with the first firework (item 1 fixed)")]
    steps.append(Step("Orgrimmar", "Orgrimmar: the start early in the decision clock's 21:01, the speaker, the opening cheer and the first firework in 0.5-3.5 s, then 20 s of fireworks on Orgrimmar's own list",
                      a, chk, timeout=200))
    for n, city, wt in ((2, "Thunder Bluff", 8), (3, "Undercity", 14)):
        tb = city == "Thunder Bluff"
        a = [lua("trtkeep() return 'fx keep'", "the keeper: an event the core's pass stopped is started again before the hop"), w(1.5),
             lua("trtkeep() return 'fx keep'"), w(1.5),
             mark("g%d" % n), say(hop(city), "FALLBACK, a GM act: the hop to the %s stand, the lead a player (the floor is the server's)" % city), w(wt)]
        a += reading("tc%d" % n, "k%d" % n, [lua("return trttbz()", "the guard: the Thunder Bluff speakers' zone read in the Setup (S7)")] if tb else [])
        chk = city_checks(city, "g%d" % n, "tc%d" % n, False, 1, "the show would be past its minutes")
        if tb:
            # the creates and deletes are judged when a speaker stands in zone 1638 (the city's list); in Mulgore the C++ fires nothing (item 6, F8)
            for c in chk:
                if c.get("expect") in (FW[0], FWGONE[0]):
                    c["when"] = ["fx tbz fire=yes"]
                    c["when_log"] = "lua"
            chk.append(F(FW[0], "wire", any_=FW[1:], after="tc%d" % n, before="tc%de" % n, when=["fx tbz fire=no"], when_log="lua",
                         quote="F8 (the C++ as it is, item 6): both Thunder Bluff speakers stand outside the zone map (Mulgore), so no firework is created in 20 s"))
        steps.append(Step(city, ("%s: the speaker and the fireworks on its own list" % city) if not tb else
                          "Thunder Bluff: the speaker, and the fireworks on its own list when a speaker stands in zone 1638 (none when both stand in Mulgore)", a, chk, timeout=140))
    steps.append(restore_step())
    steps.append(tg_clear_step())
    c = Card("fx-horde", "Horde", lead, "Fireworks Show: Orgrimmar, Thunder Bluff, Undercity", [setup] + steps, EST_HORDE,
             "the show needs the lead at the Orgrimmar stand with the events off, the Thunder Bluff speakers' zone, and the decision clock set to the card's minutes",
             header_horde(), {}, COVERS)
    c.header_world = HEADER_WORLD_DC
    c.runline = RUNLINE_DC
    return c


COVERS = ["modules/mod-event-fireworks-show/", "sql:world.game_event:6", "sql:world.game_event_gameobject:6", "sql:world.gameobject_template:180703-180749"]

# the world header of a show card on the decision clock (the old one's clock paragraph and the 2-minute passes replaced)
HEADER_WORLD_DC = (
    "ONE CARD, RUN TWICE: on a C++ world (C++ run: w2, mod-event-fireworks-show loaded: the speakers fire, summon and delete the fireworks and cheer) and on a rows world (rows run: w1, the module not loaded, "
    "the rows package drives the speakers). w2 and w1 are defaults (Windows first): ANY LAB WORLD WITH THE DECISION CLOCK (a TW_LAB_TESTS build: `.debug clock`, the `Decision clock:` line of `.server info`), LINUX OR WINDOWS, ALONE ON THE WORLD: "
    "`.event start 6` is world-wide (every player of the world meets the show), the world's own game-event pass stops it at every minute's pass (second :01-:03: the module's scheduler and the rows' schedule row "
    "of event 6 both ask for the next minute), and the card keeps the show up by reading `.event 6`; "
    "no step carries an `expect_fail`: the rows package ships with the cards, so a red rows run is a rows defect. The world picks the mode; the card neither cleans nor switches it, and the speakers' fireworks are the world proof (W2, recorded). "
    "`depends` holds the module, the rows update of the rows package (R1, `fx-rows`, ids 5502801-5502899, the dated update 20261119080000) and the harness crate. "
    "Quote keys: W / S / T / F / C / G = the row ids of SHEET section 1; item N = the module defect N of SHEET 8.2; R1 = the rows package. "
    "THE EVENT CANNOT START ITSELF IN THE LAB: game_event 6 starts only under a parent event 34 / 38 / 41 / 42 in a night-hour minute 0-9, so the card starts it by hand, "
    "and the Setup's premises read that no parent (34, 38, 41, 42) and no event 39 is active. A world where one is active is dirty: the card cannot judge and the Restore leaves event 6 alone. "
    "The parents are game_event windows on the REAL clock (no schedule row; the decision clock does not move them), dated 34 January 1-2, 38 February 8-9, 41 June 5-6, 42 October 1-2; do not run on those real days. "
    "A show left on by an aborted run (event 6 alone) is stopped in the Setup. "
    "RUN WITH `--timeout` AT LEAST THE CARD'S `timeout`: the runner caps a card at 600 s unless told. "
    "THE MODULE'S CLOCK: a start at any second before hh:09:58 cheers and fires 1 s later; the first fire at hh:09:58 or later stops the show with a cheer; from hour 0 minute 9 second 30 under event 34 the New Year bang, never in a card. "
    "Plays like a player: the lead stands at the stand and the show is read on the wire (`go+` / `go-` / `sound object`); the lead is a player from the Setup's `.gm off` on (a GM sees what a player does not, SHEET 4), "
    "and the GM commands are only the hops (`.go xyz`), the event (`.event start` / `.event stop` / `.event <id>`), `.gps` and the decision clock (`.debug clock offset` / `.debug clock clear`). "
    "Every GM line is a FALLBACK, marked where it stands. A firework is summoned and deleted at once by the C++ (about 1 s on rows until the core request FX-C3 lands, D4), so each is read as a `go+` and a `go-` count. "
    "The wire has no speaker guid on a create and prints a sound's object by entry or guid, so the clauses read counts, positions and sound ids (SHEET points not followed). "
    "No fight: nothing to kill, no aiinfo (`[preconditions] lab = false`). Do not run between 02:00 and 03:00 real: event 152 makes map-0 console errors. ")

RUNLINE_DC = ("# C++ run: w2, the world with mod-event-fireworks-show loaded. Rows run: w1, the world with the module not loaded. Those are defaults (Windows first): the card runs on any C++ / rows lab world "
              "with the decision clock, Linux or Windows, ALONE on the world (`.event start` is world-wide, and the decision clock is the world's). It needs no overlay: event 6 is started by hand.")

DC_CLOCK = (
    "THE CLOCK IS THE DECISION CLOCK, NOT THE REAL ONE (it overrides the client's minute of the older cards). The lab worlds decide by `LabClock::Local()` = the real localtime plus an offset a GM sets "
    "with `.debug clock offset <seconds>` (whole minutes, the seconds stay real): the module's speakers (`event_fireworks_show.cpp`, LocalNow), its scheduler (`event_fireworks_show_scheduler.cpp`, IsHourBeginning) "
    "and the rows' time conditions (`Conditions.cpp`, CONDITION_TIME_IN_HOUR 112, the minute windows of the speakers' rows) all read it. The card sets it itself, so it runs at any real hour, reads it to the second "
    "from the `Decision clock:` line of `.server info` (synced before and after each shift; a shift needs a sync under 5 s old and wakes the event pass at once) and clears it in its last step. "
    "Event 6 is never started by its window here (no parent), so a shift's own pass can only stop it. Release: `trt-0.2.1-0df1e971e-b383b27b03` or later.")


def common_known(extra):
    return ("KNOWN FAILS: (1) none for the rows: R1 (`fx-rows`, the dated update 20261119080000) ships with these cards and is in `depends`, so no step carries an `expect_fail`; a rows world without it is not a rows world for this card. "
            "(2) D4 (the firework's life: deleted at once on C++, about 1 s on rows) and the next-fire timer of a speaker in a cell no update reaches are not equal yet: the core requests FX-C3 and FX-C4 are filed with the rows; "
            "neither shows on these cards (F6 counts `go-` lines in a 20 s window, the lead stands in updated cells). D2 / D3 / D8 (the clock's grain, the entry pick, the bang) are equal now: the summon entry from object data and the time-of-hour condition are on the line. "
            "(3) DECISIONS 5 (the rotation fixed to 0, in the module fix and the rows): the tap prints no rotation, so the cards have no clause on it. "
            "(4) The card judges the module as its fix leaves it (items 1, 2, 3, 4, 5 and 7 of SHEET 8.2): the opening cheer with the first fire, the stop cheer at hh:09:58-10:00; the New Year bang is never in a card." + extra)


def header_show():
    return [
        "Lead faction: One (Alliance cities and neutral Booty Bay: Stormwind, Ironforge, Rut'theran and Booty Bay)",
        DC_CLOCK,
        "WINDOW: any real hour, not 02:00-03:00 real (event 152's map-0 console errors), and not on a parent's real day; the card shifts the decision clock to 20:10 in its Setup, jumps it to 21:01 before Stormwind, "
        "to 21:07 before the Show and to 21:09 after the 21:08 pass, over minutes where nothing is read, and clears it in its last step; about 8 min (at most 10 min). "
        "STATE IT HOLDS: game_event 6 and the world's decision clock offset for the length of the card. ALONE ON ITS WORLD for game_event 6 and for the decision clock: NOT WITH fx-horde (the other card starts the same event), "
        "with no card that starts 6, 34, 38, 39, 41 or 42, and with no other card that shifts the decision clock (fx-goblets, fx-goblets-off, the Westfall clock cards). If a run is aborted before its last step the offset stays: "
        "`.debug clock clear` by hand before the next card on that world (a card started with an offset left is cannot_judge at its premise). The card timeout and every step timeout hold the waits: run it with `--timeout %d`." % timeout_of(EST_SHOW),
        "WHAT THE RESTORE UNDOES: the show is stopped (`.event stop 6`) if the card left it on and the world was clean at the Setup, read again with `.event 6`, and stopped once more if it stuck; "
        "the speakers leave with the event and the fireworks delete themselves; the last step clears the decision clock's offset and reads it back as 0. What stays: the lead at the Booty Bay stand, god mode (no `.god off`), "
        "nothing in the database but `game_event_status`, which the stop deletes. A dirty world (an event 6 / 34 / 38 / 39 / 41 / 42 active at the Setup) is left as found.",
        "THE STEPS: Setup (the events read, no speaker; the decision clock's offset 0 as a premise, set to 20:10, the gate); Off-minute (S1, S2, G7, G11, G6, T1: the show started at the decision clock's 20:10 makes no firework in 30 s); "
        "Stormwind (a real second 0-12, a jump to 21:01, the start at once: S1, G7, T2, T4, F1, F3, F4, F6, G10), "
        "Ironforge, Rut'theran (the alias branch: the speakers stand in Teldrassil, the Darnassus list) and Booty Bay (the Stranglethorn alias) each as a 20 s reading window, all in the decision clock's minutes 1-7; "
        "Show (a real second 5-18, a jump to 21:07, the start at once: S1, T2 again); "
        "Stop (the 21:08 pass G3, S2; a jump to 21:09, the restart S1, G7, the stop cheer from 21:09:52 to the 21:10 pass, C1, C2, C3, T5, the pass times recorded G10); "
        "Restore; Clock restored (`.debug clock clear`, the offset reads 0). "
        + common_known(" (5) Thunder Bluff's speakers may stand in Mulgore (open check 6.2): that city is the Horde card's."),
        "SHEET POINTS NOT FOLLOWED: (1) the cheer's text `sound object <id> at Cheer Speaker`: the tap prints the entry or the guid, so the clause reads `sound object 857N at `; "
        "(2) F6 \"each `go+` has its `go-` within 4.5 s\" is read as a count of the `go-` lines (the wire has no per-guid pairing); T4's \"every gap\" is not read per speaker (no speaker guid on a create); "
        "(3) the Tour is four steps, one per city, so a late city is cannot-judge alone; the Show and Stop steps are cut so the cheer's anchor and window are in one step (the SHEET's cut put the anchor in the Show); "
        "(4) F5 (the rotation) has no clause (DECISIONS 5, with the rows package); "
        "(5) NOT AS THE SHEET HAS IT, the minutes are sampled (2026-11-24: the schedule's minutes are parameters; the card proves the edges): T1 is read at 20:10-20:11, the first minute after the show's minutes "
        "(the SHEET's any minute 10-59; the old card's any client minute 12-55); the Tour runs at 21:01-21:04 and the Show at 21:07; the minutes 20:11-20:59 and the rest of the Tour's minutes to 21:06 are jumped, "
        "where the old card only waited for the clock and judged nothing. The Stop watches the 21:08 and 21:10 passes in real time; "
        "(6) the passes come every minute now (not every 2 minutes as the SHEET's D16 and G10 say), and the old odd / even phase guess is gone; "
        "(7) REDUCED (2026-11-24: no step waits for a clock minute or watches a pass without a claim of its own): the waits for 21:01:05 and 21:07:05 are a jump early in the minute; "
        "the restart after the 21:08 pass and its stop by the 21:09 pass are dropped (G3 a second time, and T4 after a restart, claim nothing the 21:08 pass and the Tour did not): "
        "the decision clock jumps to 21:09 after the 21:08 pass, and the one restart there stands through the stop cheer. About 8 min.",
    ]


def header_horde():
    return [
        "Lead faction: Orko (Horde cities: Orgrimmar, Thunder Bluff and the Undercity ruins)",
        DC_CLOCK,
        "WINDOW: any real hour, not 02:00-03:00 real (event 152's map-0 console errors), and not on a parent's real day; the card shifts the decision clock to 21:01 in its Setup, early in the minute (the Tour starts at once) "
        "and clears it in its last step; about 5 min (at most 6 min). "
        "STATE IT HOLDS: game_event 6 and the world's decision clock offset for the length of the card. ALONE ON ITS WORLD for game_event 6 and for the decision clock: NOT WITH fx-show (the other card starts the same event), "
        "with no card that starts 6, 34, 38, 39, 41 or 42, and with no other card that shifts the decision clock (fx-goblets, fx-goblets-off, the Westfall clock cards). If a run is aborted before its last step the offset stays: "
        "`.debug clock clear` by hand before the next card on that world (a card started with an offset left is cannot_judge at its premise). The card timeout and every step timeout hold the waits: run it with `--timeout %d`." % timeout_of(EST_HORDE),
        "WHAT THE RESTORE UNDOES: if the show is still on after the Tour, the Restore stops it by hand (S2), reads `.event 6` again, stops once more if it stuck, "
        "and reads 10 s of no speaker and no firework; the last step clears the decision clock's offset and reads it back as 0. What stays: the lead in Undercity, god mode (no `.god off`), nothing in the database but `game_event_status`, which the stop deletes. "
        "A dirty world (an event 6 / 34 / 38 / 39 / 41 / 42 active at the Setup) is left as found.",
        "THE STEPS: the Setup reads the zone of the two Thunder Bluff speakers' spots (`.gps` on the lead standing there, S7 recorded), the decision clock's offset 0 as a premise, a real second 0-12, set to 21:01, the gate; "
        "Orgrimmar (the start at once, early in the decision clock's 21:01: S1, G7, T2, T4, F1, F3, F4, F6, G10), "
        "Thunder Bluff (the stand halfway between the speaker 370473 and its list: S1 judged; F3, F6 judged when a speaker stands in zone 1638, and no firework when both stand in Mulgore, F8) and the Undercity ruins "
        "(the alias branch F3: the speakers stand in Tirisfal Glades, the Undercity list; the speaker 364174 is 4 yd from the stand), each a 20 s reading window in the decision clock's minutes 1-7; "
        "the Restore (S2, G11: the show stopped by hand); Clock restored (`.debug clock clear`, the offset reads 0). "
        + common_known(""),
        "SHEET POINTS NOT FOLLOWED: (1) as the Alliance card's: the cheer text, F6 as a count, T4's gaps, the Tour as one step per city; (2) the SHEET's `end by client minute 6` is the late gate at each city (the decision clock's minute 1-7); "
        "(3) Thunder Bluff is judged by the zone the Setup reads (open check 6.2 settled by the run): in 1638 as the other cities, in Mulgore no firework (F8, the C++ as it is); "
        "(4) NOT AS THE SHEET HAS IT, the minutes are sampled (2026-11-24: the schedule's minutes are parameters; the card proves the edges): the Tour runs at 21:01-21:03 of the decision clock, "
        "set in the Setup, instead of a wait of up to 57 min for the client's minute 1-3; the card watched no pass in that wait, so no pass it judged goes unwatched. "
        "The passes come every minute now (not every 2 minutes as the SHEET's D16 and G10 say). "
        "(5) REDUCED (2026-11-24: no step watches a pass without a claim of its own): the Restore no longer waits for the core's pass to stop the show (G3, G10): "
        "that is the same pass fx-show's Stop watches at 21:08 and 21:10; here the show is stopped by hand. The wait for 21:01:05 is a jump early in the minute. About 5 min.",
    ]


CARDS = []


def render(c):
    L = []
    L.append("# GENERATED by test-cases/Fireworks-Show/fx_cards.py -- edit the script and run it again (python -I), never this file.")
    L.append("# Spec: test-cases/Fireworks-Show/SHEET.md (rows of section 1 are cited in the quotes; sections 5 and 5.1 are the card's plan).")
    L.append(getattr(c, "runline", None) or "# C++ run: i1, the world with mod-event-fireworks-show loaded. Rows run: i3, the world with the module not loaded. Those are defaults: the card runs on any C++ / rows lab world, Linux or Windows (w2 / w1 included), ALONE on the world (`.event start` is world-wide).")
    L.append(getattr(c, "plays", None) or "# Plays like a player: %s stands in the cities and reads the show; GM only for the hops, the event and the reads (`.event <id>`, `.gps`). Every other GM line is a FALLBACK, marked where it stands." % c.lead)
    for ln in wrap_comment("# ", c.header_world):
        L.append(ln)
    for h in c.header:
        for ln in wrap_comment("# ", h):
            L.append(ln)
    L.append("")
    if c.expect_fail:
        L.append("expect_fail = { %s }" % ", ".join("%s = %s" % (k, tv(v)) for k, v in c.expect_fail.items()))
    L.append("timeout = %d" % c.timeout)
    L.append('trash = "n/a"')
    L.append('trash_why = "no fight: the cities are friendly, nothing is killed (open check 6.5 for the stands)"')
    L.append("setup_reason = %s" % jstr(c.setup_why))
    L.append("")
    L.append("[needs]")
    L.append('module = "mod-event-fireworks-show"')
    L.append("exclusive_world = true")
    L.append('knobs = ["clock"]')
    L.append("needs_two_bot = false")
    L.append("reload = false")
    L.append("")
    L.append("[card]")
    L.append("id = %s" % jstr(c.cid))
    L.append("title = %s" % jstr(c.title))
    L.append('family = "fx"')
    L.append("generated_by = %s" % jstr(GENERATED_BY))
    L.append('suites = ["Fireworks-Show"]')
    L.append("duration = %s" % jstr(duration_of(c.est)))
    L.append("covers = [")
    for cv in c.covers:
        L.append("  %s," % jstr(cv))
    L.append("]")
    L.append('dungeon = "Fireworks-Show"')
    L.append("depends = [")
    for d in getattr(c, "depends", None) or ["core:modules/mod-event-fireworks-show/", "core:sql/database_updates/world/20261119080000_world.sql", "trt:crates/trt/"]:
        L.append("  %s," % jstr(d))
    L.append("]")
    L.append("")
    L.append("[preconditions]")
    L.append("lab = false")
    L.append("")
    L.append("[env]")
    L.append("party = [%s]" % jstr(c.lead))
    L.append("group = false")
    L.append("")
    for st in finish(c.steps[0], c.steps[1:]):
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


# ==== the Toasting Goblets cards (event 39): SHEET 10.7 / 10.8. They send no `.event start`, `.event stop` or `.event disable`: the next pass undoes it on both modes,
# so each card runs in its real hours and reads the server's clock (`.server info`, the world's localtime to the second).
GOBLET = 180754
GOBLET_G = 387569
GOBLET_GUID = "[0xf110%06x%06x]" % (GOBLET, GOBLET_G)  # a gameobject spawn's guid as the wire prints it: `0xf110` + the entry + the database guid
REVELER = 15694
REVELER_G = 202588
TOAST_ITEM = 21267
GOB_HOP = (0, -8849.5, 638.5, 96.6, "the goblet stand: between goblet 387569 and Reveler 202588, 5 yd from each")
GOB_GOBLET = (-8851.89, 643.2)


def hms(h, m, s=0):
    return h * 3600 + m * 60 + s


LUA_TG = (
    "trtG = {} "
    # the server's clock: `.server info` (a player command) prints `Server Time: <day>, dd.mm.yyyy hh:mm:ss`, the server's localtime to the second; the frame keeps its
    # offset to the client's GetTime() (the half second the print cuts off is added), and the last `Driven by:` line of `.event <id>` for TG21
    "if not tgCF then tgCF = CreateFrame('Frame') tgCF:RegisterEvent('CHAT_MSG_SYSTEM') end "
    "tgCF:SetScript('OnEvent', function() local t = arg1 or '' local _, _, h, mi, s = string.find(t, 'Server Time: .- (%d+):(%d+):(%d+)') "
    "if h then tgOff = h * 3600 + mi * 60 + s + 0.5 - GetTime() tgSyncT = GetTime() end if string.find(t, 'Driven by: ', 1, true) == 1 then tgDB = t end end) "
    # the server's second of the day (before the first sync the client's hour and minute)
    "function tgnow() if tgOff then return math.mod(GetTime() + tgOff, 86400) end local h, m = GetGameTime() return h * 3600 + m * 60 end "
    "function tgclk(n) n = n or tgnow() return string.format('%02d:%02d:%02d', math.floor(n / 3600), math.floor(math.mod(n, 3600) / 60), math.floor(math.mod(n, 60))) end "
    "function tgsync(k) if tgSyncT and GetTime() - tgSyncT < 5 then return 'fx srv ' .. k .. '=ok ' .. tgclk() end return 'fx srv ' .. k .. '=none' end "
    # the card's clock gate: seconds of the day a..b (a window that wraps midnight when a > b); outside it the card is cannot_judge
    "function tgwin(k, a, b) local n = tgnow() local ok if a <= b then ok = n >= a and n <= b else ok = n >= a or n <= b end "
    "return 'fx ' .. k .. ' clk=' .. (ok and 'ok' or 'out') .. ' ' .. tgclk(n) end "
    "function tgat(a) return tgnow() >= a end "
    # the server's second a as the client's time: the anchor of a pass (recorded)
    "function tgmark(k, a) if tgnow() >= a then if not trtG[k] then trtG[k] = tgOff and (a - tgOff) or GetTime() end return true end return false end "
    "function tgsince(k, s) return trtG[k] ~= nil and GetTime() - trtG[k] >= s end "
    "function tgrec(k) local t = trtG[k] if not t then return 'fx rec ' .. k .. '=none' end "
    "return 'fx rec ' .. k .. '=read at ' .. tgclk(tgOff and math.mod(t + tgOff, 86400) or nil) .. ' t=' .. string.format('%.1f', t) end "
    "function tgstamp(k) trtG[k] = GetTime() return 'fx stamp ' .. k end "
    # the next hh:10:00 (this hour's if it is still ahead, else the next hour's; never 02:10, event 152's hour) as the client's time
    "function tgoff(k) local n = tgnow() local t = math.floor(n / 3600) * 3600 + 600 if t <= n then t = t + 3600 end "
    "if math.mod(math.floor(t / 3600), 24) == 2 then t = t + 3600 end trtG[k] = GetTime() + t - n return 'fx off ' .. k .. ' at ' .. tgclk(math.mod(t, 86400)) end "
    # TG21: the `Driven by:` line names exactly one driver: an owner (a module, or `<core>`) with hardcoded 1, or `window/schedule` with hardcoded 0 and a schedule row
    "function tgw6(k) local d = tgDB tgDB = nil if not d then return 'fx w6 ' .. k .. '=none' end "
    "local _, _, o, hc, sc = string.find(d, '^Driven by: (.-); hardcoded (%d+)(.*)$') "
    "local ok = o ~= nil and ((o ~= 'window/schedule' and hc == '1') or (o == 'window/schedule' and hc == '0' and string.find(sc, '^; schedule %d+/%d+') ~= nil)) "
    "return 'fx w6 ' .. k .. '=' .. (ok and 'one driver' or 'bad') .. ' (' .. d .. ')' end "
    # an item count in the bags (benilla's 1.12 API has no GetItemCount)
    "function tgcount(id) local n = 0 for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then local _, c = GetContainerItemInfo(b, s) n = n + (c or 1) end end end return n end "
    "function tguse(id) for b = 0, 4 do for s = 1, GetContainerNumSlots(b) do local l = GetContainerItemLink(b, s) "
    "if l and string.find(l, 'item:' .. id .. ':', 1, true) then UseContainerItem(b, s) "
    "return 'fx use ' .. b .. ' ' .. s end end end return 'fx use none' end "
    # the Reveler's gossip as the open gossip frame shows it (GetGossipText keeps the last window's text after it closed, so the frame must be up), then the kiss
    # (the click selected the Reveler: the lead is not a GM, so DoEmote names it)
    "function tggossip(k) if not (GossipFrame and GossipFrame:IsVisible()) then return 'fx gos ' .. k .. '=closed' end local t = GetGossipText() or '' "
    "return 'fx gos ' .. k .. '=' .. ((string.find(t, 'could use a kiss', 1, true)) and 'kiss' or 'none') end "
    "function tgkiss(k) DoEmote('KISS') CloseGossip() return 'fx kiss ' .. k .. ' at ' .. (UnitName('target') or 'none') end "
    "return 'fx goblet helpers'")

def _dc_lua(src):
    """The helpers for a card that shifts the world's decision clock: the frame reads the `Decision clock:` line (the clock the server decides by, with its offset)
    instead of `Server Time:` (the real clock); tgshift sets the offset so the decision clock reads a given minute of the day, the seconds stay real."""
    old = "local _, _, h, mi, s = string.find(t, 'Server Time: .- (%d+):(%d+):(%d+)') "
    new = "local _, _, h, mi, s, o = string.find(t, 'Decision clock: %d+%-%d+%-%d+ (%d+):(%d+):(%d+) %(offset (%-?%d+) s%)') "
    assert src.count(old) == 1
    src = src.replace(old, new)
    old = "if h then tgOff = h * 3600 + mi * 60 + s + 0.5 - GetTime() tgSyncT = GetTime() end "
    assert src.count(old) == 1
    src = src.replace(old, "if h then tgOff = h * 3600 + mi * 60 + s + 0.5 - GetTime() tgSyncT = GetTime() tgDO = tonumber(o) end ")
    extra = (
        # the offset the last `Decision clock:` line showed
        "function tgoffread(k) if not tgDO then return 'fx doff ' .. k .. '=none' end return 'fx doff ' .. k .. '=' .. tgDO end "
        # set the offset so the decision clock reads hh:mm (the new offset is the shown one plus the minutes to go, whole minutes; nothing is sent on a stale sync)
        "function tgshift(k, h, m) if not (tgDO and tgSyncT and GetTime() - tgSyncT < 5) then return 'fx shift ' .. k .. '=nosync' end "
        "local d = math.mod(h * 60 + m - math.floor(tgnow() / 60), 1440) if d < 0 then d = d + 1440 end "
        "local n = tgDO + d * 60 SendChatMessage('.debug clock offset ' .. n, 'SAY') return 'fx shift ' .. k .. '=sent ' .. n end "
        # the offset read after `.debug clock clear` (the stamp is dropped first, so a line from before cannot answer)
        "function tgoffdrop() tgDO = nil return 'fx doff dropped' end "
        "function tgoffnow() if not tgDO then return 'fx clock off=none' end return 'fx clock off=' .. tgDO end ")
    tail = "return 'fx goblet helpers'"
    assert src.count(tail) == 1
    return src.replace(tail, extra + tail)


LUA_TG_DC = _dc_lua(LUA_TG)

GOB_COMMON = (
    "ONE CARD, RUN ON EVERY WORLD (C++ and rows: the same clauses, judged the same way wherever the scheduler lives). The core, the module or the schedule row of SHEET 10.5 may drive "
    "event 39; the card reads the outcome only. TG21 (the `Driven by:` line of `.event 39`) is judged on every world as the one invariant all three share: exactly one driver, "
    "`<owner>; hardcoded 1` (the core's `<core>` or the module's name) or `window/schedule; hardcoded 0; schedule <condition>/<hold>`; `window/schedule; hardcoded 1` (nothing drives) "
    "or a plain window with no schedule row is red. "
    "THE CARD SENDS NO `.event start`, `.event stop` OR `.event disable` (D17, D18: the next pass undoes it within a minute on both modes), so it runs in the real hours of its window "
    "(its own header names them; 231 queues it inside). THE CLOCK IS THE SERVER'S, TO THE SECOND: `.server info` (a player command) prints `Server Time: <day>, dd.mm.yyyy hh:mm:ss` "
    "(the world's localtime); the card's frame keeps its offset to the client's GetTime(), syncs in the Setup and again before each window, and every window below is in server seconds. "
    "A card started outside its window is cannot_judge, never red. Do not run between 02:00 and 03:00: event 152 makes map-0 console errors. "
    "Plays like a player: One stands at the Stormwind goblet stand, reads the wire (`go+` / `go-` of the goblet entry %d, `spell .. by %d`), kisses a Reveler, opens its gossip and takes a goblet with a click; "
    "the lead is a player from `.gm off` on and the GM commands are only the hop (`.go xyz`), god mode and the reads (`.event <id>`), each marked where it stands. "
    "The goblet One takes is read by its database guid: the wire's guid of a gameobject spawn is `0xf110` + the entry + the guid (six hex digits each), so goblet %d is `%s`. "
    "Quote keys: HE = src/game/HardcodedEvents.cpp; TG = the mechanic rows of SHEET 9.2 and 10.3; D = the parity rows of 10.6. "
    "`.event info <id>` of the SHEET is `.event <id>` here (the command's own form: the table's empty subcommand, `Chat.cpp:210`; `.event info 39` is refused)." % (GOBLET, REVELER, GOBLET_G, GOBLET_GUID))


def tg_sync(tag, why, dc=False, off0=False):
    """The server's clock to the second: `.server info` and the frame's offset (a premise of the windows after it).
    dc: the decision clock (`Decision clock:`) instead of `Server Time:`; off0: also the premise that its offset is 0 (no card left one)."""
    what = "`Decision clock:`" if dc else "`Server Time:`"
    a = [mark(tag), say(".server info", "the server's clock to the second (%s, a player command): %s" % (what, why)), w(1.5), lua("return tgsync('%s')" % tag, "the sync's answer")]
    if off0:
        a.append(lua("return tgoffread('%s')" % tag, "the offset the decision clock shows"))
    a += [w(1), mark(tag + "e")]
    c = [E("fx srv %s=ok" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
           quote="the server's %s reached the card's clock (%s); otherwise no window of the card can be placed" % (what, why))]
    if off0:
        c.append(E("fx doff %s=0" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True,
                   quote="the decision clock's offset is 0 (`(offset 0 s)`): a card before this one left no offset; otherwise the run is cannot_judge (`.debug clock clear` by hand, then run again)"))
    return a, c


def tg_shift(tag, h, m, why):
    """Set the decision clock to hh:mm (the seconds stay real): `.debug clock offset <s>` from the lead's chat; 5 s for the event pass it wakes."""
    a = [mark(tag), lua("return tgshift('%s', %d, %d)" % (tag, h, m), "FALLBACK, a GM act: the decision clock set to %02d:%02d (%s)" % (h, m, why)), w(5), mark(tag + "e")]
    c = [E("fx shift %s=sent" % tag, "lua", after=tag, before=tag + "e", mn=1, premise=True, quote="the shift was sent on a fresh sync (a stale sync sends nothing)"),
         E("Decision clock offset set to ", "chat", after=tag, before=tag + "e", mn=1, mx=1,
           quote="the server took the offset: `Decision clock offset set to <N> s.` once; the decision clock now reads %02d:%02d (%s)" % (h, m, why))]
    return a, c


def tg_clear_step():
    """The last step of a card that shifted the decision clock: `.debug clock clear`, the offset read back as 0."""
    a = [mark("c0"), lua("return tgoffdrop()", "the stamp of the last `Decision clock:` line is dropped, so only the lines after the clear answer"), say(".debug clock clear", "FALLBACK, a GM act: the decision clock's offset cleared"), w(1.5),
         say(".server info", "the decision clock and the real one, read after the clear"), w(1.5), lua("return tgoffnow()", "the offset the last `Decision clock:` line showed"), w(1), mark("c1")]
    chk = [E("Decision clock offset cleared.", "chat", after="c0", before="c1", mn=1, quote="the server took the clear: `Decision clock offset cleared.`"),
           E("(offset 0 s)", "chat", after="c0", before="c1", mn=2, literal=True, quote="the clear's `Decision clock:` line and `.server info`'s both show `(offset 0 s)`"),
           E("fx clock off=0", "lua", after="c0", before="c1", mn=1, quote="the last `Decision clock:` line shows offset 0 (`fx clock off=<n>` with any other n, or none, is red): the world's clock is the real one again")]
    return Step("Clock restored", "The decision clock's offset is cleared (the world decides by its real clock again)", a, chk, timeout=120)


def tg_read39(tag):
    """`.event 39` and TG21's driver."""
    a = [mark(tag), say(".event 39", "FALLBACK, a GM read: the event as the server holds it"), w(1.5), lua("return tgw6('39')", "TG21: the driver of the line"), w(1), mark(tag + "e")]
    c = [E("Event 39: ", "chat", after=tag, before=tag + "e", mn=1, premise=True, quote="G2: `.event 39` answers (the premise: the event is known)"),
         E("Driven by: ", "chat", after=tag, before=tag + "e", mn=1, mx=1, quote="TG21: `.event 39` prints its `Driven by:` line once (GameEventMgr's owner and schedule)"),
         E("fx w6 39=one driver", "lua", after=tag, before=tag + "e", mn=1,
           quote="TG21: event 39 has exactly one driver: an owner with hardcoded 1 (`<core>` while the core drives it, the module's name on a C++ world after the move) or "
                 "`window/schedule; hardcoded 0; schedule 5502897/0` (a rows world); `window/schedule; hardcoded 1` or no schedule row is red (the line itself is in the chat)")]
    return a, c


def tg_setup(k, lo, hi, window, evs, text, parent=True, shift_to=None, dc=False):
    """Common Setup: GM on, god on, the helpers, the server clock, the hop to the stand as a player, the events read, the clock gate. `evs`: (event, state, why) with state True active, False not, None recorded.
    shift_to (h, m): the decision clock set to h:m here; dc: the decision clock's helpers and its offset 0 as a premise, the shift left to a later step."""
    dc = dc or bool(shift_to)
    a = [mark("s0"), mark("ai", "the lab proof is the mark alone: the card has no creature to fight, so no `.npc aiinfo` and no knob line (`lab = false`)"),
         say(".gm on"), w(1), lua(LUA_TG_DC if dc else LUA_TG, "the card's Lua helpers: the server clock and anchors, TG21's driver, the bag count, the gossip and the kiss"),
         say(".god on", "FALLBACK, setup: god mode on in every card"), w(1), SELF, w(0.5), say(".unaura 25947", "FALLBACK, setup: the Infatuation of an earlier run off the lead (a Reveler does not cast it on one who has it)"), w(0.5)] + ([say(".event start 38", "FALLBACK, setup: the parent event of the goblets, started by hand before the hop, so the Reveler is at the stand when it streams (an error when a lab window already runs it)"), w(2)] if parent else []) + [
         say(".tele goldshire", "FALLBACK, setup: away from the stand first, so the hop streams it anew when the lead logged in there"), w(3),
         mark("g0"), say(FLOOR.go(*GOB_HOP), "FALLBACK, setup: the hop to the goblet stand (the floor is the server's, fx_floor.tsv)"), w(12)] + GM_OFF + [mark("g0e")]
    if parent:
        chk = [E("seen %d " % REVELER, "wire", after="g0", before="g0e", mn=1, premise=True,
                 quote="TG15 (the premise): a Reveler stands at the Stormwind stand (`seen 15694 ` in the 14 s of the hop and the `.gm off`)")]
    else:
        chk = [F("seen %d " % REVELER, "wire", after="g0", before="g0e",
                 quote="TG15: no Reveler stands at the Stormwind stand without a parent (`seen 15694 ` is absent in the 14 s of the hop and the `.gm off`; the Reveler spawns only under events 34 / 38)")]
    sa, sc = tg_sync("sv", "the Setup's sync", dc=dc, off0=dc)
    a += sa
    chk += sc
    if shift_to:
        # the decision clock to the card's hour: shifted, settled, read again; the clock gate below runs on it
        sa, sc = tg_shift("sh", shift_to[0], shift_to[1], "the card's own hour, whatever the real one")
        a += sa
        chk += sc
        sa, sc = tg_sync("sv2", "the sync after the shift", dc=True)
        a += sa
        chk += sc
    for ev, st, why in evs:
        a += info_read("v%d" % ev, ev)
        chk.append(E("Event %d: " % ev, "chat", after="v%d" % ev, before="v%de" % ev, mn=1, premise=True, quote="G2: `.event %d` answers (the premise: the event is known)" % ev))
        if st is True:
            chk.append(E(" [active]", "chat", after="v%d" % ev, before="v%de" % ev, mn=1, premise=True, quote=why))
        elif st is False:
            chk.append(F(" [active]", "chat", after="v%d" % ev, before="v%de" % ev, premise=True, quote=why))
    ra, rc = tg_read39("d9")
    a += ra
    chk += rc
    a += [mark("ck"), lua("return tgwin('%s', %d, %d)" % (k, lo, hi), "the clock gate: %s" % window), w(1), mark("cke"),
          say(".gm visible on", "FALLBACK, setup: the lead is visible after the reads: a unit sees, pulls and touches One as any player"), w(0.5)]
    chk.append(E("fx %s clk=ok" % k, "lua", after="ck", before="cke", mn=1, premise=True,
                 quote="the server clock reads the card's window (%s); otherwise the card is started outside its hours and cannot be judged, never red" % window))
    chk.append(FERR("s0", "a console error while the Setup plays"))
    return Step("Setup", text, a, chk, control=True, timeout=300, ferr=False)


def kiss_block(tag, positive, why):
    """The Reveler as a player meets it: a click opens its gossip (read by the open gossip frame), then a /kiss; the wire says whether Infatuation 25947 came."""
    a = [mark(tag + "0"), A({"click": REVELER_G, "no_service": "continue"}, "One right-clicks Reveler %d: the click selects it and opens its gossip (a click with no gossip goes on, "
                                                                               "and the gossip read then says `closed`)" % REVELER_G), w(1.5),
         lua("return tggossip('%s')" % tag, "whether the open gossip offers the kiss (menu 8137 in the window, 8081 out of it)"), w(0.5),
         mark(tag + "k"), lua("return tgkiss('%s')" % tag, "One's /kiss at the Reveler"), w(4), mark(tag + "1")]
    chk = []
    if positive:
        chk += [E("fx kiss %s at Stormwind Reveler" % tag, "lua", after=tag + "k", within=2, mn=1, premise=True,
                  quote="the /kiss is at a Reveler: the click selected it"),
                E("fx gos %s=kiss" % tag, "lua", after=tag + "0", before=tag + "k", mn=1,
                  quote="TG14: in the window the Reveler's open gossip has \"could use a kiss\" (%s)" % why),
                E("spell 25947 by %d" % REVELER, "wire", after=tag + "k", within=3, mn=1,
                  quote="TG13: in the window a kiss at a Reveler draws Infatuation 25947 within 3 s (%s; EventAI 1569402: emote 58 received, the cast with no delay)" % why)]
    else:
        chk += [E("fx kiss %s at Stormwind Reveler" % tag, "lua", after=tag + "k", within=2, mn=1, premise=True,
                  quote="the /kiss is at a Reveler: the click selected it (else the forbid below would pass on nothing)"),
                E("fx gos %s=none" % tag, "lua", after=tag + "0", before=tag + "k", mn=1,
                  quote="TG14: outside the window the Reveler's open gossip has no \"could use a kiss\" (%s)" % why),
                F("spell 25947 by %d" % REVELER, "wire", after=tag + "k", before=tag + "1",
                  quote="TG13: outside the window a kiss draws no Infatuation 25947 in the 4 s after it (%s)" % why)]
    return a, chk


def card_goblets():
    # what the module decides, and nothing else: the first pass at minute 10 of a night hour under a parent starts 39, a goblet is taken and
    # respawns after 120 s, the first pass at minute 21 stops 39; one pass before the start and one before the stop are the negative edges
    setup = tg_setup("gob", hms(3, 0), hms(1, 50), "03:00:00-01:50:00 on the real clock (the offset is still 0 here; the card runs at most about 10 min and never into 02:00-03:00 real)",
                     [(34, False, "G2: event 34 is not active (the overlay of 38 is the parent; 34 would make the New Year's show)"),
                      (38, True, "TG4: event 38 is active (the lab overlay around the real run time); otherwise the card has no parent and cannot be judged"),
                      (6, None, None)],
                     "Setup: god mode, the hop to the Stormwind goblet stand, the decision clock's offset 0, events 34, 38, 6 and 39 read (TG15, TG21), the real clock outside 01:50-02:59", dc=True)
    # Start: the shift lands at 18:09:0x-18:09:3x (the seconds stay real, so the card waits for a real second 0-25 first)
    ya, yc = tg_sync("y0", "the sync before the seconds' wait", dc=True)
    sa, sc = tg_sync("y1", "the sync before the shift", dc=True)
    ka, kc = tg_shift("sg", 18, 9, "the last minute before the goblets' minutes 10-20 of a night hour")
    la, lc = tg_sync("y2", "the sync after the shift", dc=True)
    ga, gc = dc_gate("wg", hms(18, 9), hms(18, 9, 45), "18:09:00-18:09:45")
    a = ya + [until("return math.mod(tgnow(), 60) <= 25", every=1, mx=45, c="a real second 0-25, so the shift lands early in the decision clock's 18:09 (at most 45 s)")] + sa + [mark("gq")] + ka + la + ga + [
        until("return tgat(%d)" % hms(18, 9, 55), every=1, mx=60, mk="gw0", c="the decision clock's 18:09:55: the start window opens (TG1)"),
        until("return tgmark('g2', %d)" % hms(18, 10), every=1, mx=30, c="the decision clock's 18:10:00 as the client's time: the pass's anchor (TG22)"),
        until("return tgsince('g2', 70)", every=1, mx=100, mk="gw1", c="the decision clock's 18:11:10: the window closes (the pass of minute 10 runs at hh:10:01 on both modes)"), w(1),
        mark("gr"), lua("return tgrec('g2')", "recorded: the decision clock's 18:10:00 on the client's clock (TG22)"), w(1), mark("gre")]
    chk = yc + sc + kc + lc + gc + [
        F("go+ %d " % GOBLET, "wire", after="gq", before="gw0",
          quote="TG3 (its edge): the pass the shift wakes and the pass of minute 9 do not start the goblets: no `go+ 180754` from the shift to 18:09:55 (`HE:567`; rows: 39 starts hh:10:01)"),
        E("go+ %d " % GOBLET, "wire", after="gw0", before="gw1", mn=20, per_unit=True,
          quote="TG1: under a parent at a night hour the pass of minute 10 starts 39: at least 20 goblets (386 are spawned in the cities) are streamed in 18:09:55-18:11:10 (`HE:525-538`, `HE:551-568`; rows: 39 at hh:10:01)"),
        E(GOBLET_GUID, "wire", after="gw0", before="gw1", mn=1, quote="TG1: goblet %d of the stand is among them (`go+ 180754 .. %s`)" % (GOBLET_G, GOBLET_GUID)),
        E("fx rec g2=read", "lua", after="gr", before="gre", mn=1, premise=True, quote="the clock ran through 18:10:00"),
        E("fx rec g2=", "lua", after="gr", before="gre", mn=1,
          quote="TG22 (recorded): the seconds of the pass after 18:10:00 are the first `go+ 180754` line's time against this line's `t=` (the decision clock's 18:10:00 on the client's clock)")]
    s_gob = Step("Start", "The decision clock is set to 18:09; no goblet until 18:09:55, then at 18:10 the goblets appear (TG3's edge, TG1, TG22 recorded)", a, chk, timeout=300)
    # Take
    a = [lua("trtG.b0 = tgcount(%d) return 'fx bag0=' .. trtG.b0" % TOAST_ITEM, "the bag count of Toasting Goblet %d before the take" % TOAST_ITEM), w(1),
         lua("CloseLoot() SetCVar('autoLootDefault', '1') return 'autoloot on'",
             "the player's right-click loot: each row is taken as the loot window opens (a Lua `LootSlot` takes nothing: it only continues a bind confirm)"), w(0.5),
         lua("return tgstamp('tk')", "the take's clock for TG9"),
         mark("tk"), A({"walk_to": list(GOB_GOBLET)}, "One walks to goblet %d (5 yd from the stand)" % GOBLET_G), w(0.5),
         mark("tc"), A({"click": {"object": GOBLET_G}}, "One uses goblet %d (a click on its spawn)" % GOBLET_G),
         until("return tgcount(%d) > trtG.b0" % TOAST_ITEM, every=0.5, mx=24, mk="tl",
               c="the Opening cast (6477, about 5 s), then the loot window, whose one row the autoloot takes: the Toasting Goblet is in the bag"),
         w(2), lua("CloseLoot() SetCVar('autoLootDefault', '0') return 'autoloot off'", "the loot window closed, the autoloot off again"), w(0.5), mark("tke"),
         lua("return 'fx bagd=' .. (tgcount(%d) - trtG.b0)" % TOAST_ITEM, "the bag count after the take minus the one before"), w(1), mark("bg"), w(0.5), mark("bge"),
         mark("us0"), lua("return tguse(%d)" % TOAST_ITEM, "One uses the Toasting Goblet: its Toast 26008 (3 charges) (recorded)"), w(1),
         lua("if SpellIsTargeting() then SpellStopTargeting() return 'fx cursor esc' end return 'fx cursor none'",
             "the Toast's spell cursor, if it still waits for a target, is cancelled as a player presses Escape: else the next click on the Reveler is taken as the Toast's target and selects nothing"), w(2), mark("us1"),
         A({"walk_to": [GOB_HOP[1], GOB_HOP[2]]}, "One walks back to the stand, within reach of the Reveler"), w(2)]
    kb, kc = kiss_block("k2", True, "the goblets are out since 18:10")
    a += kb
    a += [until("return tgsince('tk', 145)", every=1, mx=200, mk="tk2", c="the take's stamp + 145 s (the `go-` comes about 6 s after the stamp, at the loot): the respawn window of goblet %d is over; the card's one real wait" % GOBLET_G), w(1)]
    chk = [E("spell 6477 by ", "wire", after="tc", before="tl", mn=1,
             quote="TG8: the click on the goblet starts the Opening cast (spell 6477, about 5 s) that opens its loot window (a chest, type 3)"),
           E("go- %d %s" % (GOBLET, GOBLET_GUID), "wire", after="tl", within=5, mn=1,
             quote="TG8: the taken goblet is consumed when it is looted, not when it is clicked: goblet %d's `go- 180754 %s` within 5 s of its row reaching the bag (glt180754, type 3; the emptied window's release)" % (GOBLET_G, GOBLET_GUID)),
           E("fx bagd=1", "lua", after="tke", before="bge", mn=1, quote="TG8: the loot gave exactly one Toasting Goblet %d: the bag count is up by 1 (`glt180754`)" % TOAST_ITEM),
           E("spell 26008 by", "wire", after="us0", before="us1", mn=0, mx=3, quote="TG10 (recorded): Toast 26008 by the lead on one use of the item (3 charges)"),
           E(GOBLET_GUID, "wire", anchor="go- %d %s" % (GOBLET, GOBLET_GUID), after="tc", plus=115, within=15, mn=1,
             quote="TG9: the taken goblet comes back 120 s after the take: a line of goblet %d's guid (its `go+`) at its `go-` + 115-130 s (the spawn's respawn)" % GOBLET_G)] + kc
    s_take = Step("Take", "One takes a goblet (the Opening cast, then the loot window, taken by the autoloot): one Toasting Goblet, the goblet is gone and comes back after 2 minutes; the kiss and the gossip work (TG8, TG9, TG10, TG13, TG14)", a, chk, timeout=400)
    # Stop: a jump to 18:20 (the pass it wakes keeps the goblets), the pass of minute 21 stops them
    xa, xc = tg_sync("yt0", "the sync before the seconds' wait", dc=True)
    sa, sc = tg_sync("yt", "the sync right before the jump to 18:20", dc=True)
    ka, kc = tg_shift("st", 18, 20, "from the end of the take over minutes 14-19 (nothing is judged there); the pass it wakes is minute 20's, the next is 21 on the natural minute")
    la, lc = tg_sync("yt2", "the sync after the jump, before the stop window", dc=True)
    ga, gc = dc_gate("stg", hms(18, 20), hms(18, 20, 45), "18:20:00-18:20:45")
    a = xa + [until("return math.mod(tgnow(), 60) <= 30", every=1, mx=65,
                    c="a real second 0-30, so the jump lands early in the decision clock's 18:20, well before the pass of minute 21 (the seconds stay real; at most a minute)")] + sa + [mark("st0")] + ka + la + ga + [
         until("return tgat(%d)" % hms(18, 20, 55), every=1, mx=70, mk="sp0", c="the decision clock's 18:20:55: the stop window opens (TG2), at most about 1 min after the jump"),
         until("return tgmark('t1', %d)" % hms(18, 21), every=1, mx=30, c="the decision clock's 18:21:00 as the client's time: the stop's anchor (TG22)"),
         until("return tgsince('t1', 70)", every=1, mx=100, mk="sp1", c="the decision clock's 18:22:10: the window closes (the pass of minute 21 runs at hh:21:01 on both modes)"), w(1),
         mark("tr"), lua("return tgrec('t1')", "recorded: the decision clock's 18:21:00 on the client's clock (TG22)"), w(1), mark("tre")]
    chk = xc + sc + kc + lc + gc + [F("go- %d %s" % (GOBLET, GOBLET_GUID), "wire", after="st0", before="sp0",
                            quote="TG2 (its edge): the pass the jump wakes (minute 20, the last of the goblets' minutes) keeps them: the stand's goblet does not leave before 18:20:55"),
                E("go- %d " % GOBLET, "wire", after="sp0", before="sp1", mn=1, per_unit=True,
                  quote="TG2: the pass of minute 21 stops 39: the goblets leave: `go- 180754 ` units in 18:20:55-18:22:10 (`HE:525-538`; rows: 39 ends hh:21:01)"),
                E("go- %d %s" % (GOBLET, GOBLET_GUID), "wire", after="sp0", before="sp1", mn=1, quote="TG2: goblet %d of the stand is among them" % GOBLET_G),
                E("fx rec t1=", "lua", after="tr", before="tre", mn=1,
                  quote="TG22 (recorded): the seconds of the stop after 18:21:00 are the first `go- 180754` of the window's time against this line's `t=` (the decision clock's 18:21:00 on the client's clock)")]
    kb, kc2 = kiss_block("k3", False, "18:22: the goblets are off again since the minute-21 pass")
    s_stop = Step("Stop", "The decision clock jumps to 18:20; the goblets stay through that pass and leave at 18:21; then a kiss at the Reveler draws nothing (TG2, TG13, TG14, TG22 recorded)", a + kb, chk + kc2, timeout=300)
    # the offset goes: clear, read back
    s_clear = tg_clear_step()
    # event 38 is not stopped here: the stop takes Revelers out with a script pending, which the server logs as an error
    c = Card("fx-goblets", "Toasting-Goblets", "One",
             "Toasting Goblets: under the overlay of event 38 the goblets start at minute 10 of a night hour, are taken for a Toasting Goblet and come back, and stop at minute 21; the Reveler's kiss follows them (TG1-TG3, TG8-TG10, TG13, TG14, TG21, TG22)",
             [setup, s_gob, s_take, s_stop, s_clear], 540,
             "the fixed cost of a run: the hop to the goblet stand (no game_tele names it), god mode, the events read and the clock gate", [], {}, ["modules/mod-event-fireworks-show/", "src/game/HardcodedEvents.cpp"])
    c.header_world = GOB_COMMON
    c.depends = ["core:src/game/HardcodedEvents.cpp", "core:src/game/GameEventMgr.cpp", "core:modules/mod-event-fireworks-show/", "trt:crates/trt/"]
    c.runline = ("# C++ run: w2. Rows run: w1 (Windows first; any world stays true in prose). Both need event 38 `[active]` for the real run time: 230 puts the event-38 window around it with a guarded UPDATE on w1 / w2 and restores it after (a game_event window is on the REAL clock, not shifted). "
                 "Alone on the world for game_event 38 and for the decision clock, and not with fx-show / fx-horde.")
    c.plays = ("# Plays like a player: One stands at the goblet stand, kisses a Reveler and takes a goblet; GM only for the hop, god mode and the reads (`.event <id>`). Every other GM line is a FALLBACK, marked where it stands.")
    c.header = [
        "Lead faction: One (Alliance: the stands chosen are Stormwind's; the festival is in both factions' cities).",
        "THE CLOCK IS THE DECISION CLOCK, NOT THE REAL ONE (this card only; it overrides the sentences above about the card's real hours and the server's `Server Time:`). The lab worlds decide by "
        "`LabClock::Local()` = the real localtime plus an offset a GM sets with `.debug clock offset <seconds>` (whole minutes, the seconds stay real); the card sets it itself, so it runs at any real hour, and reads "
        "the clock from the `Decision clock:` line of `.server info` (the offset is shown in it). Worlds: w2 for C++, w1 for rows (Windows first); any world stays true in prose. Release: "
        "`trt-0.2.1-0df1e971e-b383b27b03` or later.",
        "WINDOW: any real hour, not 02:00-03:00 real (event 152's map-0 console errors; the Setup's gate refuses a start at 01:50-02:59 real); the card shifts the decision clock to 18:09 in its Start step, jumps it to 18:20 "
        "after the take and clears it in its last step; about 8 min (at most 10 min); the one real wait is the goblet's 120 s respawn. STATE IT HOLDS: game_event 38 from the lab overlay (the card sends no `.event`; event 38 is a game_event window on the REAL clock, "
        "not shifted: 230 puts it around the real run time with a guarded UPDATE on w1 / w2 and restores it after, and the card still reads it `[active]` as its premise); the world's decision clock offset for the length of the card; "
        "the lead at the goblet stand, god mode on, one Toasting Goblet in the bag (the goblet respawns after 120 s). ALONE ON ITS WORLD for game_event 38 and for the decision clock: no Darkmoon, Westfall or "
        "fireworks / goblets card on that world meanwhile; NOT WITH fx-show / fx-horde. If a run is aborted before its last step the offset stays: `.debug clock clear` by hand before the next card on that world "
        "(a card started with an offset left is cannot_judge at its premise). Run it with `--timeout` at least the card's `timeout`.",
        "THE STEPS: Setup (TG15 premise, the decision clock's offset is 0 as the premise; events 34 / 38 / 6 / 39 read, TG21 judged, the real clock's gate); Start (a real second 0-25, the decision clock set to 18:09, the gate; "
        "TG3's edge: no `go+ 180754` from the shift to 18:09:55; TG1: 20 or more `go+` in 18:09:55-18:11:10, the stand's goblet among them, TG22 recorded); Take (the autoloot on, the click's Opening cast 6477, the loot window's row taken by the autoloot; TG8 the goblet's `go-` "
        "by guid within 5 s of the row in the bag and the bag count up by 1, TG10 recorded, TG13 and TG14 positive, TG9 the goblet's guid back at its `go-` + 115-130 s); "
        "Stop (a real second 0-30, a jump to 18:20, the gate; TG2: the stand's goblet stays through the pass it wakes, then `go-` in 18:20:55-18:22:10, the stand's goblet among them, TG22 recorded; TG13, TG14 negative after it); Clock restored (`.debug clock clear`, the offset reads 0). "
        "NOT AS THE SHEET HAS IT: (1) the gossip of TG14 is read as `GetGossipText()` while the gossip frame is open (the call keeps the last window's text after it closed); "
        "(2) TG9's window counts from the goblet's `go-`, not the click (the Opening cast and the loot lie between them, about 6-10 s, TG8).",
        "DROPPED OR REDUCED (2026-11-24: the card proves what the module decides, the start at minute 10, the take and the respawn, the stop at minute 21, and nothing else; "
        "the schedule's minutes and hours are parameters): TG4 (no goblets in a day hour under a parent) is dropped: the hour gate is the same comparison as the minute gate, whose edges the card proves; "
        "TG3 (none in the show's minutes 0-9) is reduced to its edge, the passes of 18:09 before the start; TG2's \"stays through minute 20\" is the one pass the jump to 18:20 wakes; "
        "TG13 and TG14 negative before the start are dropped (the negative after the stop stays); TG5 (no parent, no goblets) and its `.event 39` read are fx-goblets-off's, not repeated here; "
        "the start and stop windows are 75 s (the passes run every minute at hh:mm:01 on both modes), not 135 s.",
    ]
    return c


def card_goblets_off():
    # the decision clock: its offset 0 in the Setup (the gate on the real clock), set to 18:09 in the Window step, the passes of 18:09-18:12 watched
    setup = tg_setup("off", hms(3, 0), hms(1, 53), "03:00:00-01:53:00 on the real clock (the offset is still 0 here; the card runs at most about 6 min and never into 02:00-03:00 real)",
                     [(34, False, "TG5: event 34 is not active (no parent); otherwise the card is on a dirty world and cannot be judged"),
                      (38, False, "TG5: event 38 is not active (no parent); otherwise the lab overlay is on this world and the card cannot be judged"),
                      (6, False, "TG5: event 6 is not active (no show under a parent)")],
                     "Setup: god mode, the hop to the Stormwind goblet stand, the decision clock's offset 0, events 34, 38, 6 and 39 read (TG21), the real clock outside 01:53-02:59", parent=False, dc=True)
    ya, yc = tg_sync("yw", "the sync before the shift", dc=True)
    ka, kc = tg_shift("sw", 18, 9, "the minute before a night hour's goblet minutes 10-20 (18:10 is fx-goblets' own window under a parent)")
    la, lc = tg_sync("yw2", "the sync after the shift", dc=True)
    ga, gc = dc_gate("wg", hms(18, 9), hms(18, 10, 10), "18:09:00-18:10:10")
    a = ya + [mark("q0")] + ka + la + ga + [
         until("return tgat(%d)" % hms(18, 11), every=2, mx=120, mk="q1",
               c="the decision clock's 18:11:00: the pass of 18:10 has run (hh:10:01 on both modes), at most about 2 min after the shift"), w(1)]
    chk = yc + kc + lc + gc + [
        F("go+ %d " % GOBLET, "wire", after="q0", before="q1",
          quote="TG5: no parent: no goblet is created by the shift's own pass and the pass of 18:09 (the last before the goblets' minutes) "
                "nor by the pass of 18:10 (where a night hour under a parent starts them), up to 18:11:00 (no parent: `event_toasting_goblets.cpp:67-69`, `HE:553-555` before the move; rows: 39's gate is false)")]
    s_wait = Step("Window", "The decision clock jumps to 18:09; through the passes of 18:09 and 18:10 of a night hour with no parent no goblet stands (TG5)", a, chk, timeout=240)
    a = info_read("e9", 39) + [w(0.5)]
    chk = [E("Event 39: ", "chat", after="e9", before="e9e", mn=1, premise=True, quote="G2: `.event 39` answers (the premise: the event is known)"),
           F(" [active]", "chat", after="e9", before="e9e", quote="TG5: `.event 39` is not active with no parent, at 18:11 (inside the goblets' minutes 10-20; judged on both modes: rows' 39 is off through its gate, the C++ does not start it)")]
    s_read = Step("Event 39", "`.event 39` says the event is not active (TG5)", a, chk, timeout=60)
    c = Card("fx-goblets-off", "Toasting-Goblets", "One",
             "Toasting Goblets: with no parent no goblet stands at minutes 9 and 10 of a night hour and event 39 is not active (TG5, TG21)",
             [setup, s_wait, s_read, tg_clear_step()], 300,
             "the fixed cost of a run: the hop to the goblet stand (no game_tele names it), god mode, the events read and the clock gate", [], {}, ["modules/mod-event-fireworks-show/", "src/game/HardcodedEvents.cpp"])
    c.header_world = GOB_COMMON
    c.depends = ["core:src/game/HardcodedEvents.cpp", "core:src/game/GameEventMgr.cpp", "core:modules/mod-event-fireworks-show/", "trt:crates/trt/"]
    c.runline = ("# C++ run: w2. Rows run: w1 (Windows first; any lab world with the decision clock stays true in prose: i1, i2, i3 included) with events 34, 38 and 6 not active. "
                 "It needs no overlay and no event of its own. Alone on the world for the decision clock, and not with fx-goblets / fx-show / fx-horde.")
    c.plays = ("# Plays like a player: One stands at the goblet stand and reads the wire; GM only for the hop, god mode and the reads (`.event <id>`). Every other GM line is a FALLBACK, marked where it stands.")
    c.header = [
        "Lead faction: One (Alliance: the stand chosen is Stormwind's; the festival is in both factions' cities).",
        "THE CLOCK IS THE DECISION CLOCK, NOT THE REAL ONE (this card only; it overrides the sentences above about the card's real hours and the server's `Server Time:`). The lab worlds decide by "
        "`LabClock::Local()` = the real localtime plus an offset a GM sets with `.debug clock offset <seconds>` (whole minutes, the seconds stay real): the goblets' scheduler of the module "
        "(`event_toasting_goblets.cpp`) and the rows' schedule row of event 39 (its time conditions, `Conditions.cpp`) read it; the card reads it from the `Decision clock:` line of `.server info`, "
        "sets it itself in the Window step, so it runs at any real hour, and clears it in its last step. The parents 34 and 38 are game_event windows on the REAL clock (no schedule row): the shift does not move them, "
        "and the card's premise is that neither is active (no lab overlay of 38 on the world). Worlds: w2 for C++, w1 for rows (Windows first); any world stays true in prose. Release: "
        "`trt-0.2.1-0df1e971e-b383b27b03` or later.",
        "WINDOW: any real hour, not 02:00-03:00 real (event 152's map-0 console errors; the Setup's gate refuses a start at 01:53-02:59 real); the card shifts the decision clock to 18:09 in its Window step "
        "and clears it in its last step; about 4 min (at most 5 min). Any world (C++ or rows) with no parent. STATE IT HOLDS: the world's decision clock offset for the length of the card (no event is started, stopped or disabled; "
        "god mode and the lead at the goblet stand stay). ALONE ON ITS WORLD for the decision clock: no other card that shifts it (fx-goblets, fx-show, fx-horde, the Westfall clock cards) on that world meanwhile; "
        "NOT WITH fx-goblets on the same world either (its overlay of 38 makes this card's premises false). If a run is aborted before its last step the offset stays: `.debug clock clear` by hand before the next card "
        "on that world (a card started with an offset left is cannot_judge at its premise). Run it with `--timeout` at least the card's `timeout`.",
        "THE STEPS: Setup (TG15 the Reveler's absence, the decision clock's offset is 0 as the premise; events 34, 38, 6 not active, `.event 39` read and TG21 judged, the real clock's gate); "
        "Window (a sync, the decision clock set to 18:09, a sync, the gate; TG5: no `go+ 180754` from the shift through the passes of 18:09 and 18:10, up to 18:11:00); "
        "Event 39 (not active at 18:11, judged); Clock restored (`.debug clock clear`, the offset reads 0). "
        "NOT AS THE SHEET HAS IT: TG5 is sampled at its edge, not over any hour's minutes 10:30-12:30 after a wait of up to 61 min (2026-11-24: the schedule's minutes are parameters; the card proves the edges): "
        "the decision clock is set to 18:09 of a night hour (fx-goblets' own hour, where a parent would start the goblets at 18:10) and the passes of minutes 9 (the last before the goblets' minutes) and 10 (the opening, "
        "the one pass where a parent would start them) are watched; minutes 11-20 add no claim of their own (2026-11-24: no watch of passes without a distinct claim) and are not watched, nor any other hour.",
    ]
    return c


def main():
    CARDS.extend([alliance_card(), horde_card(), card_goblets(), card_goblets_off()])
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
