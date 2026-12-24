import os
import subprocess

SRC = r"c:\Users\25091\Desktop\数据挖掘\实验4"
OUT_DATA = r"D:\Antigravity\数据挖掘实验4\data"
JAVA = r"D:\weka\Weka-3-8-6\jre\zulu17.32.13-ca-fx-jre17.0.2-win_x64\bin\java.exe"
WEKA = r"D:\weka\Weka-3-8-6\weka.jar"

os.makedirs(OUT_DATA, exist_ok=True)


def run_weka_stdout(args):
    res = subprocess.run([JAVA, "-cp", WEKA] + args, capture_output=True, text=True, check=True)
    return res.stdout


# 1. XOR: convert CSV -> ARFF, and create NumericToNominal (all or class)
xor_raw_arff = os.path.join(OUT_DATA, "XOR_raw.arff")
with open(xor_raw_arff, "w", encoding="utf-8", newline="\n") as f:
    f.write(run_weka_stdout(["weka.core.converters.CSVLoader", os.path.join(SRC, "XOR.csv")]))

xor_nom_arff = os.path.join(OUT_DATA, "XOR.arff")
subprocess.run(
    [JAVA, "-cp", WEKA, "weka.filters.unsupervised.attribute.NumericToNominal", "-R", "last", "-i", xor_raw_arff, "-o", xor_nom_arff],
    check=True,
)

# 2. Iris datasets: clean whitespace & empty rows, produce consistent ARFFs
def clean_csv(in_path, out_path, drop_first_col=False):
    rows = []
    with open(in_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f):
            s = line.strip()
            if not s or all(ch == "," for ch in s):
                continue
            parts = [p.strip() for p in s.split(",")]
            if drop_first_col:
                parts = parts[1:]
            rows.append(",".join(parts))
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rows) + "\n")
    return len(rows) - 1


# Keep original iris.csv cleaned (without Species_No) as iris.arff, and also keep iris_with_no.csv just in case
n_iris = clean_csv(os.path.join(SRC, "iris.csv"), os.path.join(OUT_DATA, "iris_clean.csv"), drop_first_col=True)
n_train = clean_csv(os.path.join(SRC, "iris-100train.csv"), os.path.join(OUT_DATA, "iris-100train_clean.csv"), drop_first_col=False)
n_test = clean_csv(os.path.join(SRC, "iris-40test.csv"), os.path.join(OUT_DATA, "iris-40test_clean.csv"), drop_first_col=False)
n_pred = clean_csv(os.path.join(SRC, "iris-prediction.csv"), os.path.join(OUT_DATA, "iris-prediction_clean.csv"), drop_first_col=True)

print(f"Cleaned rows: iris={n_iris}, train={n_train}, test={n_test}, pred={n_pred}")

# Write ARFF files with unified nominal class order {Setosa,Versicolor,Verginica}
def csv_to_iris_arff(csv_path, arff_path, relation_name):
    with open(csv_path, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    data_lines = lines[1:]
    header = [
        f"@relation {relation_name}",
        "",
        "@attribute Petal_width numeric",
        "@attribute Petal_length numeric",
        "@attribute Sepal_width numeric",
        "@attribute Sepal_length numeric",
        "@attribute Species_name {Setosa,Versicolor,Verginica}",
        "",
        "@data",
    ]
    with open(arff_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(header + data_lines) + "\n")


csv_to_iris_arff(os.path.join(OUT_DATA, "iris_clean.csv"), os.path.join(OUT_DATA, "iris.arff"), "iris")
csv_to_iris_arff(os.path.join(OUT_DATA, "iris-100train_clean.csv"), os.path.join(OUT_DATA, "iris-100train.arff"), "iris")
csv_to_iris_arff(os.path.join(OUT_DATA, "iris-40test_clean.csv"), os.path.join(OUT_DATA, "iris-40test.arff"), "iris")
csv_to_iris_arff(os.path.join(OUT_DATA, "iris-prediction_clean.csv"), os.path.join(OUT_DATA, "iris-prediction.arff"), "iris")

# Copy ionosphere.arff cleanly
with open(os.path.join(SRC, "ionosphere.arff"), "r", encoding="utf-8") as f_in:
    content = f_in.read()
with open(os.path.join(OUT_DATA, "ionosphere.arff"), "w", encoding="utf-8", newline="\n") as f_out:
    f_out.write(content)

print("All ARFF files prepared in", OUT_DATA)
