"""Study planner: split topics across days with revision slots."""
import argparse, json
def plan(topics, days):
    schedule = {f"Day {i+1}": [] for i in range(days)}
    for i, t in enumerate(topics):
        schedule[f"Day {i % days + 1}"].append(t)
    for d in schedule: schedule[d].append("Revision + practice questions")
    return schedule
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("topics", nargs="+"); p.add_argument("--days", type=int, default=7)
    a = p.parse_args(); print(json.dumps(plan(a.topics, a.days), indent=2))
