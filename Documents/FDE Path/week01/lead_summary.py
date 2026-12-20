import csv
import json

by_model = {}
by_status = {}

with open("week01/leads.csv", newline="") as f:
    for row in csv.DictReader(f):
        model = row["model"]
        status = row["status"]
        by_model[model] = by_model.get(model, 0) + 1
        by_status[status] = by_status.get(status, 0) + 1

summary = {"by_model": by_model, "by_status": by_status}

with open("week01/summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print("Saved week01/summary.json")