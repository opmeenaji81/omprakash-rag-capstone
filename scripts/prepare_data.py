import ast, json, re, shutil
from pathlib import Path
import pandas as pd
from huggingface_hub import hf_hub_download, list_repo_files

REPO = "theatticusproject/cuad"
OUT = Path("data/contracts")
OUT.mkdir(parents=True, exist_ok=True)

MAP = {
    "termination": ["Termination For Convenience"],
    "notice": ["Notice Period To Terminate Renewal"],
    "lock_in": ["Renewal Term", "Minimum Commitment"],
    "deposit": [],
}

def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())

def spans(row, cols):
    out = []
    for c in cols:
        v = row[c]
        if isinstance(v, str) and v.strip().startswith("["):
            out += ast.literal_eval(v)
    return out

csv_path = hf_hub_download(REPO, "CUAD_v1/master_clauses.csv", repo_type="dataset")
df = pd.read_csv(csv_path)

needed = [c for cols in MAP.values() for c in cols]
missing = [c for c in needed if c not in df.columns]
if missing:
    print("Missing columns:", missing)
    print("Available:", list(df.columns))
    raise SystemExit(1)

all_files = list_repo_files(REPO, repo_type="dataset")
txt_files = {
    norm(Path(f).stem): f
    for f in all_files
    if f.startswith("CUAD_v1/full_contract_txt/") and f.endswith(".txt")
}
print("txt files found:", len(txt_files))

with_clause, without = [], []
for _, r in df.iterrows():
    labels = {k: spans(r, cols) for k, cols in MAP.items()}
    key = norm(Path(r["Filename"]).stem)
    if key not in txt_files:
        continue
    (with_clause if any(labels.values()) else without).append((key, labels))

chosen = with_clause[:12] + without[:3]

labels_out = {}
for i, (key, labels) in enumerate(chosen, start=1):
    p = hf_hub_download(REPO, txt_files[key], repo_type="dataset")
    short = f"contract_{i:02d}"
    shutil.copy(p, OUT / f"{short}.txt")
    labels_out[short] = labels

Path("data/labels.json").write_text(json.dumps(labels_out, indent=2), encoding="utf-8")
print(f"Saved {len(labels_out)} contracts")