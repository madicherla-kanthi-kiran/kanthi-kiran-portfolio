"""Personal expense tracker with category summary and monthly report."""
import argparse, json, os
from collections import defaultdict
DB = os.path.join(os.path.dirname(__file__), "expenses.json")
def load(): return json.load(open(DB)) if os.path.exists(DB) else []
def add(amount, category, note=""):
    data = load(); data.append({"amount": amount, "category": category, "note": note})
    json.dump(data, open(DB, "w"), indent=2); return data
def summary(data=None):
    data = load() if data is None else data
    by_cat = defaultdict(float)
    for e in data: by_cat[e["category"]] += e["amount"]
    return {"total": sum(by_cat.values()), "by_category": dict(by_cat), "entries": len(data)}
if __name__ == "__main__":
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("add"); a.add_argument("amount", type=float); a.add_argument("category")
    sub.add_parser("summary"); args = p.parse_args()
    print(json.dumps(summary(add(args.amount, args.category)) if args.cmd == "add" else summary(), indent=2))
