import csv
import config, pipeline

rows = list(csv.DictReader(open(config.ROOT / "tests" / "test_queries.csv", encoding="utf-8")))
out = config.ROOT / "results" / "results.csv"
if out.exists():
    raise SystemExit("results/results.csv already exists (it may hold your marks). Rename it first.")
fields = ("id query ontology route concepts doc_ids distances chunks referrals seconds answer "
          "relevant_count correctness faithfulness relevance pass notes").split()
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=fields, restval="")
    w.writeheader()
    for row in rows:
        for use in (True, False):
            r = pipeline.answer(row["query"], use_ontology=use)
            c = r["chunks"]
            w.writerow({"id": row["id"], "query": row["query"], "ontology": "on" if use else "off",
                        "route": r["route"], "concepts": "; ".join(r["concepts"]),
                        "doc_ids": "; ".join(x["id"] for x in c), "distances": "; ".join(str(x["distance"]) for x in c),
                        "chunks": "\n---\n".join(x["text"] for x in c), "referrals": "; ".join(r["referrals"]),
                        "seconds": r["seconds"], "answer": r["answer"]})
            f.flush()
            print(row["id"], "on " if use else "off", r["route"], r["seconds"], "s")
