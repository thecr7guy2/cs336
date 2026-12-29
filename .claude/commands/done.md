---
description: Close the day, update the scoreboard, draft the tweet
---
1. Ask three things: what did you do, what did you get wrong or find surprising, how many minutes?
2. Have Sai explain today's idea from memory. Name what was missing, plainly.
3. Run `python3 tools/score.py`. Append to `log` in `dashboard/progress.json`: `{"day", "date", "minutes", "did", "learned"}`, in Sai's words, course facts only. Set `updated`.
4. Add the idea to `recall.md`.
5. Run `tools/deploy.sh` to update the dashboard on the home server. If the server is unreachable, say so and carry on; the local files are the source of truth.
6. If the day produced something useful to a reader (see CLAUDE.md), draft one tweet under 280 characters; otherwise say there is nothing worth posting and skip it. Put the draft into `posts/x.md` and show it. At the end of a module, draft the LinkedIn post: what helped, what was interesting, what went wrong.
7. Complete today's `chatlog/` file. Update "Where we are" in `CLAUDE.md`. Commit. End with tomorrow's first move in one line.
