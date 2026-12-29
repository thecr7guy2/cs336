"""Run the Assignment 1 tests and write the result into dashboard/progress.json."""
import json, pathlib, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
root = pathlib.Path(__file__).resolve().parent.parent
with tempfile.TemporaryDirectory() as tmp:
    out = pathlib.Path(tmp) / "r.xml"
    subprocess.run(["uv", "run", "pytest", "-q", f"--junitxml={out}"], cwd=root / "a1-basics", stdout=subprocess.DEVNULL)
    if not out.exists():
        sys.exit("pytest produced no report; scoreboard left unchanged")
    cases = list(ET.parse(out).iter("testcase"))
bad = lambda c: any(c.find(t) is not None for t in ("failure", "error", "skipped"))
passed = sorted(c.get("name") for c in cases if not bad(c))
p = root / "dashboard" / "progress.json"
d = json.loads(p.read_text())
known = {t for s in d["stations"] for t in s["tests"]}
if len(cases) < len(known):
    sys.exit(f"only {len(cases)} tests ran (import error?); scoreboard left unchanged")
new = sorted(set(passed) - set(d["passed"])); lost = sorted(set(d["passed"]) - set(passed))
d["passed"] = passed
p.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
print(f"{len(set(passed) & known)}/{len(known)} passing"); print("new:", new); print("lost:", lost)
