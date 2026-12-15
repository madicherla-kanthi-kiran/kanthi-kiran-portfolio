"""Lightweight AppSec scanner: secrets, dangerous calls, weak crypto."""
import argparse, re, os, json
RULES=[("hardcoded-secret",r"(password|api_key|secret)\s*=\s*['\"][^'\"]+['\"]","HIGH"),
("shell-exec",r"os\.system|subprocess.*shell\s*=\s*True","HIGH"),
("weak-hash",r"hashlib\.(md5|sha1)\(","MEDIUM"),
("eval-use",r"\beval\s*\(","HIGH")]
def scan(path):
    findings=[]
    for root,_,files in os.walk(path):
        for f in files:
            if f.endswith(".py"):
                with open(os.path.join(root, f), errors="ignore") as fh:
                    text = fh.read()
                for name, pattern, sev in RULES:
                    if re.search(pattern,text): findings.append({"file":f,"rule":name,"severity":sev})
    return findings
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("path"); a=p.parse_args()
    print(json.dumps(scan(a.path),indent=2))
