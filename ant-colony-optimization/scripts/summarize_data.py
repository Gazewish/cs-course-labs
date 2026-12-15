import csv
from collections import defaultdict
from pathlib import Path

DATA = Path(r"D:\Antigravity\蚁群算法实验\data")
FIGS = Path(r"D:\Antigravity\蚁群算法实验\figures")


def read_bs(name):
    with (DATA / name).open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    hdr = rows[6]
    return [dict(zip(hdr, r)) for r in rows[7:] if len(r) == len(hdr)]


print("=== Exported View PNGs ===")
for p in sorted(FIGS.glob("*.png")):
    print(f"  {p.name}: {p.stat().st_size} bytes")

print("\n=== EXP 1: Distance Compare ===")
rows = read_bs("exp1_distance_compare.csv")
by_run = defaultdict(list)
for r in rows:
    by_run[int(r["[run number]"])].append(r)
for rn in sorted(by_run):
    rs = sorted(by_run[rn], key=lambda x: int(x["[step]"]))
    nf = next((int(x["[step]"]) for x in rs if float(x["near-food"]) < 135), None)
    ff = next((int(x["[step]"]) for x in rs if float(x["far-food"]) < 135), None)
    ne = next((int(x["[step]"]) for x in rs if float(x["near-food"]) == 0), None)
    fe = next((int(x["[step]"]) for x in rs if float(x["far-food"]) == 0), None)
    tot = int(rs[-1]["[step]"])
    print(f"  Run {rn}: near_disc={nf}, far_disc={ff}, near_empty={ne}, far_empty={fe}, total={tot}")

print("\n=== EXP 2: No Evap Compare ===")
rows = read_bs("exp2_no_evap_compare.csv")
by_ev = defaultdict(lambda: defaultdict(list))
for r in rows:
    by_ev[r["evaporation-rate"]][int(r["[run number]"])].append(r)
for ev in ["0.05", "0"]:
    print(f"  evap={ev}:")
    for rn in sorted(by_ev[ev]):
        rs = sorted(by_ev[ev][rn], key=lambda x: int(x["[step]"]))
        t50 = next((x for x in rs if int(x["[step]"]) == 50), rs[-1])
        t130 = next((x for x in rs if int(x["[step]"]) == 130), rs[-1])
        last = rs[-1]
        print(
            f"    Run {rn}: total={last['[step]']}, "
            f"t50_green={t50['green-patches']}, t50_mean={float(t50['mean-chemical']):.2f}, "
            f"t130_green={t130['green-patches']}, t130_mean={float(t130['mean-chemical']):.2f}, "
            f"end_green={last['green-patches']}, end_max={float(last['max-chemical']):.1f}"
        )

print("\n=== EXP 2a: Evaporation ===")
by_val = defaultdict(list)
for r in read_bs("exp2a_evaporation.csv"):
    by_val[r["evaporation-rate"]].append(int(float(r["ticks"])))
for k in ["0", "0.02", "0.05", "0.1", "0.2"]:
    vs = by_val[k]
    print(f"  evap={k:4s}: {vs} -> avg={sum(vs)/len(vs):.1f}")

print("\n=== EXP 2b: Population ===")
by_val = defaultdict(list)
for r in read_bs("exp2b_population.csv"):
    by_val[r["population"]].append(int(float(r["ticks"])))
for k in ["30", "60", "100"]:
    vs = by_val[k]
    print(f"  pop={k:3s}: {vs} -> avg={sum(vs)/len(vs):.1f}")

print("\n=== EXP 2c: Diffusion ===")
by_val = defaultdict(list)
for r in read_bs("exp2c_diffusion.csv"):
    by_val[r["diffusion-rate"]].append(int(float(r["ticks"])))
for k in ["0", "40", "80"]:
    vs = by_val[k]
    print(f"  diff={k:2s}: {vs} -> avg={sum(vs)/len(vs):.1f}")

print("\n=== EXP 3: ACO Params ===")
for fn in [
    "exp3_aco_default.csv",
    "exp3_aco_beta0.csv",
    "exp3_aco_beta1.csv",
    "exp3_aco_alpha0.csv",
    "exp3_aco_alpha3.csv",
    "exp3_aco_rho09.csv",
]:
    rs = read_bs(fn)
    lens = [float(x["best-length"]) for x in rs]
    u130 = [int(float(x["first-under-130"])) for x in rs]
    fg = [int(float(x["best-found-gen"])) for x in rs]
    print(
        f"  {fn:22s}: lens={[round(x, 2) for x in lens]} avg={sum(lens)/len(lens):.2f} | u130={u130} | found_gen={fg}"
    )

print("\n=== EXP 4: ACO Arena (6 runs) ===")
rows = read_bs("exp4_aco_arena_curve.csv")
by_run = defaultdict(list)
for r in rows:
    by_run[int(r["[run number]"])].append(r)
for rn in sorted(by_run):
    rs = sorted(by_run[rn], key=lambda x: int(x["[step]"]))
    last = rs[-1]
    print(
        f"  ACO Run {rn}: final={float(last['best-length']):.2f}, u130={last['first-under-130']}, best_gen={last['best-found-gen']}"
    )

print("\n=== EXP 4: GA Arena (6 runs) ===")
rows = read_bs("exp4_ga_arena_curve.csv")
by_run = defaultdict(list)
for r in rows:
    by_run[int(r["[run number]"])].append(r)
for rn in sorted(by_run):
    rs = sorted(by_run[rn], key=lambda x: int(x["[step]"]))
    last = rs[-1]
    print(f"  GA  Run {rn}: final={float(last['best-length']):.2f}, best_gen={last['best-found-gen']}")

print("\n=== Snapshots metadata ===")
for fn in ["exp4_aco_snapshot.csv", "exp4_ga_snapshot.csv"]:
    for r in read_bs(fn):
        print(f"  {fn}: best={float(r['best-length']):.2f}, gen={r['best-found-gen']}, tour={r['best-tour']}")
