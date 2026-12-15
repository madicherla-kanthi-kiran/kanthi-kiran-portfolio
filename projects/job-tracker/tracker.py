"""Job application tracker CLI with JSON storage and stats."""
import argparse, json, os
DB = os.path.join(os.path.dirname(__file__), "applications.json")
def load(): return json.load(open(DB)) if os.path.exists(DB) else []
def save(data): json.dump(data, open(DB, "w"), indent=2)
def add(company, role, status="applied"):
    data = load(); data.append({"company": company, "role": role, "status": status}); save(data); return data
def stats(data=None):
    data = load() if data is None else data
    out = {}
    for a in data: out[a["status"]] = out.get(a["status"], 0) + 1
    return {"total": len(data), "by_status": out}
if __name__ == "__main__":
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("add"); a.add_argument("company"); a.add_argument("role")
    sub.add_parser("stats")
    args = p.parse_args()
    print(json.dumps(stats(add(args.company, args.role)) if args.cmd == "add" else stats(), indent=2))
