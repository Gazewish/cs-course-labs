import csv
import os
import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(r"D:\Antigravity\蚁群算法实验")
MODELS_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
FIG_DIR = BASE_DIR / "figures"

NETLOGO_DIR = Path(r"D:\netlogo")
JAVA_EXE = NETLOGO_DIR / "runtime" / "bin" / "java.exe"
NETLOGO_JAR = NETLOGO_DIR / "app" / "netlogo-7.0.4.jar"

EXPERIMENTS = [
    # 实验一与实验二（蚁群觅食）
    ("ants-food.nlogox", "Exp1_DistanceCompare", "exp1_distance_compare.csv"),
    ("ants-food.nlogox", "Exp2_NoEvapCompare", "exp2_no_evap_compare.csv"),
    ("ants-food.nlogox", "Exp2a_Evaporation", "exp2a_evaporation.csv"),
    ("ants-food.nlogox", "Exp2b_Population", "exp2b_population.csv"),
    ("ants-food.nlogox", "Exp2c_Diffusion", "exp2c_diffusion.csv"),
    ("ants-food.nlogox", "Exp_Snapshots", "exp_ants_snapshots.csv"),
    # 实验三（ACO-TSP 参数实验）
    ("aco-tsp.nlogox", "ACO_Default", "exp3_aco_default.csv"),
    ("aco-tsp.nlogox", "ACO_Beta0", "exp3_aco_beta0.csv"),
    ("aco-tsp.nlogox", "ACO_Beta1", "exp3_aco_beta1.csv"),
    ("aco-tsp.nlogox", "ACO_Alpha0", "exp3_aco_alpha0.csv"),
    ("aco-tsp.nlogox", "ACO_Alpha3", "exp3_aco_alpha3.csv"),
    ("aco-tsp.nlogox", "ACO_Rho09", "exp3_aco_rho09.csv"),
    # 实验四（GA vs ACO 擂台赛 + 实景截图）
    ("aco-tsp.nlogox", "ACO_ArenaCurve", "exp4_aco_arena_curve.csv"),
    ("aco-tsp.nlogox", "ACO_Snapshot", "exp4_aco_snapshot.csv"),
    ("ga-tsp.nlogox", "GA_ArenaCurve", "exp4_ga_arena_curve.csv"),
    ("ga-tsp.nlogox", "GA_Snapshot", "exp4_ga_snapshot.csv"),
]


def run_experiment(model_file: str, exp_name: str, out_csv: str, threads: int = 4) -> None:
    model_path = MODELS_DIR / model_file
    out_path = DATA_DIR / out_csv
    # Snapshots write fixed filenames -> force 1 thread
    if "Snapshot" in exp_name:
        threads = 1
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
        str(threads),
    ]
    t0 = time.time()
    print(f"[RUN] {model_file} :: {exp_name} -> {out_csv}", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    dt = time.time() - t0
    if res.returncode != 0:
        print(f"[ERR] {exp_name} failed in {dt:.1f}s (code={res.returncode})")
        print("STDOUT:", res.stdout[-1200:])
        print("STDERR:", res.stderr[-1200:])
        sys.exit(res.returncode)
    print(f"[OK]  {exp_name} finished in {dt:.1f}s", flush=True)


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    resume = "--resume" in sys.argv
    t0 = time.time()
    max_threads = max(1, min(6, os.cpu_count() or 4))
    for model_file, exp_name, out_csv in EXPERIMENTS:
        if resume and (DATA_DIR / out_csv).exists() and (DATA_DIR / out_csv).stat().st_size > 100:
            print(f"[SKIP] {exp_name} ({out_csv} already exists)", flush=True)
            continue
        run_experiment(model_file, exp_name, out_csv, threads=max_threads)
    print(f"\n=== ALL {len(EXPERIMENTS)} EXPERIMENTS COMPLETED IN {time.time() - t0:.1f}s ===")


if __name__ == "__main__":
    main()
