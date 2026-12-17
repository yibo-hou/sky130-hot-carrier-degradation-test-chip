"""Recompute headline results from the archived scalar measurements, offline."""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "results"


def rows(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def main():
    values = {}
    for row in rows("measurements.csv"):
        key = row["deck"], row["measurement"]
        number = float(row["value"])
        check(key not in values and math.isfinite(number), str(key))
        values[key] = number
    check(len(values) == 279, "Incomplete measurement archive")
    freq = rows("frequencies.csv")
    edges = rows("transitions.csv")
    check(len(freq) == 15 and len(edges) == 6, "Unexpected summary size")
    for corner in ("SS", "TT", "FF"):
        points = [x for x in freq if x["corner"] == corner]
        check([x["ring"] for x in points] == list("ABBBC"), corner)
        for point in points:
            ring = point["ring"]
            deck = {"A": f"tb2_{corner}_meas.cir", "B": f"tb3_{corner}_meas.cir",
                    "C": f"tb4_{corner}_final_v2.cir"}[ring]
            suffix = "_" + point["setting"][2:] if ring == "B" else ""
            node = {"A": "roa", "B": "rob", "C": "roc1"}[ring]
            osc = values[deck, f"freq_{node}{suffix}_mhz"]
            out = values[deck, f"freq_out{suffix}_mhz"]
            ratio = values[deck, "div_ratio" + suffix]
            check((osc, out, ratio) == tuple(float(point[k]) for k in
                  ("oscillator_MHz", "output_MHz", "division_ratio")), deck)
            # Allow for independent rounding of the printed HSPICE measurements.
            check(math.isclose(osc / out, ratio, rel_tol=1e-4), deck)
        check(all(abs(float(x["division_ratio"]) - 32) < 0.05 for x in points),
              f"Check archived divide-by-32 readings in {corner}")
        check(all(float(x["output_MHz"]) < 50 for x in points), f"OUT limit in {corner}")
        b_rates = [float(x["oscillator_MHz"]) for x in points[1:4]]
        check(b_rates[0] > b_rates[1] > b_rates[2], f"RO B load ordering in {corner}")
        if corner == "TT":
            ref = float(points[0]["oscillator_MHz"])
            errors = [f / (ref * target) - 1 for f, target in zip(b_rates, (0.50, 0.33, 0.25))]
            check(all(abs(error) <= 0.25 for error in errors), "RO B target tolerance")
            print("TT   RO B errors vs targets " + ", ".join(f"{e:+.1%}" for e in errors))
        deck5 = f"tb5_{corner}_meas.cir"
        check(values[deck5, "sel2_input_after"] < 0.9 and
              all(values[deck5, f"sel{i}_{when}"] > 0.9
                  for i in (1, 2) for when in ("before", "after")), f"Select retention in {corner}")
        check(values[deck5, "shutdown_swing"] < 1e-6 and
              math.isclose(values[deck5, "freq_before_mhz"], values[deck5, "freq_after_mhz"],
                           rel_tol=1e-4), f"Check archived restart in {corner}")
        timings = [x for x in edges if x["corner"] == corner]
        check([x["edge"] for x in timings] == ["rise", "fall"], corner)
        for x in timings:
            deck = f"tb4_{corner}_final_v2.cir"
            prefix = "tr" if x["edge"] == "rise" else "tf"
            fast = values[deck, prefix + "_roc1"] * 1e12
            slow = values[deck, prefix + "_roc2"] * 1e12
            ratio = values[deck, x["edge"] + "_ratio"]
            check(math.isclose(fast, float(x["fast_ps"])) and
                  math.isclose(slow, float(x["slow_ps"])) and
                  ratio == float(x["slow_over_fast"]) and
                  math.isclose(slow / fast, ratio, rel_tol=1e-4), deck)
        print(f"{corner}  RO A {float(points[0]['oscillator_MHz']):8.2f} MHz"
              f"  OUT {float(points[0]['output_MHz']):6.2f} MHz"
              f"  RO C rise/fall " + " / ".join(f"{float(e['slow_over_fast']):.2f}x" for e in timings))
    idle, active = (values[f"tb_power{i}_TT_meas.cir", "total_power"] for i in (1, 2))
    print(f"TT   Output active {active*1000:.4f} mW, idle {idle*1000:.4f} mW"
          f"  ({1 - idle / active:.2%} reduction)")
    print("Verified 15 frequency rows and 6 transition rows against the archived scalars.")


if __name__ == "__main__":
    main()
