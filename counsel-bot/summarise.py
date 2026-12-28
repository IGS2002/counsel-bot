"""Run AFTER you have filled the marking columns in results.csv."""
import pandas as pd
import config

df = pd.read_csv(config.ROOT / "results" / "results.csv", encoding="utf-8-sig")
returned = df["doc_ids"].fillna("").apply(lambda s: len([x for x in s.split(";") if x.strip()]))
df["p_at_4"] = (df["relevant_count"] / returned.where(returned > 0)).where(returned > 0, 0)
passed = df["pass"].astype(str).str.strip().str.lower().isin(["yes", "pass", "1", "1.0", "y"])
for mode in ("on", "off"):
    part = df[df["ontology"] == mode]
    first = part[part["id"] <= 10]
    print(f"\nONTOLOGY {mode.upper()}")
    if first[["relevant_count", "correctness", "faithfulness", "relevance"]].isna().any().any() or part["pass"].isna().any():
        print("Marking is not finished. Fill every mark first.")
        continue
    print(first[["p_at_4", "correctness", "faithfulness", "relevance"]].mean().round(2).to_string())
    print("Routes passed:", passed[part.index].sum(), "of", len(part))
    if mode == "on":
        print("Ontology tests passed:", passed[part.index][part["id"].isin([3, 5, 9, 14])].sum(), "of 4")
    print("Mean seconds:", round(part["seconds"].mean(), 1))
