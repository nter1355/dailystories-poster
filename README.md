# dailystories-poster

Posts the coded reels to Instagram on a schedule, from GitHub's servers (GitHub Actions), so no PC has to stay on.

- **@dailystories1355**: 2 a day, **@the.moar.u.know**: 2 a day, between 10am and 10pm Los Angeles time.
- The workflow (`.github/workflows/post.yml`) runs every 30 minutes and posts whatever is due. Each run records what it posted in `posted*.json` and `autopost-log.txt` (access keys blanked out). Stats go to `stats*.csv` every night.
- Videos: `videos*/manifest.json` (captions etc.) on `main`; the mp4 files on the `videos` branch.
- The Instagram key is the `CONFIG_JSON` secret (the whole `config.json` from the PC). It is never stored in the code.

**Pause posting:** Actions tab → "Post reels" → ⋯ → Disable workflow.
**Test the connection:** Actions tab → "Post reels" → Run workflow → command `check`.

**What gets made next:** `ideas/` (see `ideas/PLAYBOOK.md`). `python3 tools/report.py` shows what's working.
