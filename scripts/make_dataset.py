import json

labels = json.load(open("data/labels.json", encoding="utf-8"))
contracts = ["contract_01", "contract_02", "contract_05",
             "contract_09", "contract_11", "contract_15"]
clauses = ["termination", "notice", "lock_in"]

items = []
for c in contracts:
    for cl in clauses:
        items.append({
            "contract": c,
            "clause": cl,
            "expected_found": len(labels[c][cl]) > 0,
        })
json.dump(items, open("eval/dataset.json", "w"), indent=2)
print(len(items), "test cases")