"""Claude Code hook: append every prompt typed in this project to prompts/<date>.md."""
import datetime, json, pathlib, sys
try:
    text = json.load(sys.stdin).get("prompt", "").strip()
    if text:
        now = datetime.datetime.now()
        path = pathlib.Path(__file__).resolve().parent.parent / "prompts" / f"{now:%Y-%m-%d}.md"
        path.parent.mkdir(exist_ok=True)
        with path.open("a") as f:
            f.write(f"## {now:%H:%M}\n\n{text}\n\n")
except Exception as e:  # never block a prompt because logging failed
    print(e, file=sys.stderr)
