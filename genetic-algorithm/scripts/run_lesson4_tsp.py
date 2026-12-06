import csv
import os
import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(r"D:\Antigravity\遗传算法实验")
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
NETLOGO_DIR = Path(r"D:\netlogo")
JAVA_EXE = NETLOGO_DIR / "runtime" / "bin" / "java.exe"
NETLOGO_JAR = NETLOGO_DIR / "app" / "netlogo-7.0.4.jar"

EXPERIMENTS = [
    ("lesson4_tsp_ga.nlogox", "TSP_Default", "lesson4_tsp_default.csv"),
    ("lesson4_tsp_ga.nlogox", "TSP_DefaultCurve", "lesson4_tsp_default_curve.csv"),
    ("lesson4_tsp_ga.nlogox", "TSP_Round1_PopSize", "lesson4_tsp_round1_pop.csv"),
    ("lesson4_tsp_ga.nlogox", "TSP_Round2_MutationRate", "lesson4_tsp_round2_mut.csv"),
    ("lesson4_tsp_ga.nlogox", "TSP_Round3_CrossoverRate", "lesson4_tsp_round3_cross.csv"),
    ("lesson4_tsp_ga.nlogox", "TSP_BestCombo", "lesson4_tsp_best_combo.csv"),
    ("lesson4_tsp_ga.nlogox", "TSP_BestCurve", "lesson4_tsp_best_curve.csv"),
]


def run_experiment(model_file: str, exp_name: str, out_csv: str) -> None:
    model_path = MODELS_DIR / model_file
    out_path = DATA_DIR / out_csv
    cmd = [
        str(JAVA_EXE),
        "-XX:MaxRAMPercentage=50",
        "-Dfile.encoding=UTF-8",
        f"-Dnetlogo.docs.dir={NETLOGO_DIR}",
        f"-Dnetlogo.models.dir={NETLOGO_DIR / 'models'}",
        f"-Dnetlogo.extensions.dir={NETLOGO_DIR / 'extensions'}",
        "--add-exports=java.base/java.lang=ALL-UNNAMED",
        "--add-exports=java.desktop/sun.awt=ALL-UNNAMED",
        "--add-exports=java.desktop/sun.java2d=ALL-UNNAMED",
        "-classpath",
        str(NETLOGO_JAR),
        "org.nlogo.headless.Main",
        "--model",
        str(model_path),
        "--experiment",
        exp_name,
        "--table",
        str(out_path),
        "--threads",
        str(max(1, min(8, os.cpu_count() or 4))),
    ]
    t0 = time.time()
    print(f"[RUN] {model_file} :: {exp_name} -> {out_csv}", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    dt = time.time() - t0
    if res.returncode != 0:
        print(f"[ERR] {exp_name} failed in {dt:.1f}s (code={res.returncode})")
        print("STDOUT:", res.stdout[-1000:])
        print("STDERR:", res.stderr[-1000:])
        sys.exit(res.returncode)
    print(f"[OK]  {exp_name} finished in {dt:.1f}s", flush=True)


def summarize_csv(csv_path: Path) -> None:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    if len(rows) <= 7:
        return
    header = rows[6]
    data = rows[7:]
    print(f"  Columns: {header} ({len(data)} rows)")
    if len(data) <= 25:
        for r in data:
            print("   ", r)
    else:
        print("   first:", data[0])
        print("   last: ", data[-1])


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    total_t0 = time.time()
    for model_file, exp_name, out_csv in EXPERIMENTS:
        run_experiment(model_file, exp_name, out_csv)
    print(f"\n=== ALL {len(EXPERIMENTS)} TSP EXPERIMENTS COMPLETED IN {time.time() - total_t0:.1f}s ===\n")
    for _, exp_name, out_csv in EXPERIMENTS:
        print(f"--- {exp_name} ({out_csv}) ---")
        summarize_csv(DATA_DIR / out_csv)


if __name__ == "__main__":
    main()
