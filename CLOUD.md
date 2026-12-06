# Running in Claude's cloud (from 2026-12-07)
This repo replaces Nikhil's Mac folder `t`. Every scheduled run is a FRESH cloud session:

## Start of every run
1. add_repo ramavathnikhil/paper-trader (access: push), then clone it as add_repo instructs
   (git clone --depth 1 ...). Work ONLY inside the clone. Use the Bash tool (not device_bash).
2. Wherever a runbook says `$HOME/mnt/t`, use the clone's root folder.
## End of every run (and after any trade opens or closes)
3. git add -A && git commit -m "<what ran, e.g. US entry check 10:20 ET>" &&
   git pull --rebase origin main && git -c push.negotiate=true push origin main
   If the push fails: pull --rebase once more and retry once. If it still fails, say so in the update
   (the evaluator will flag the gap). Never force-push. Never commit secrets.
## Notes
- Alpaca Paper Trading connector works the same in the cloud. Keys are never stored in this repo.
- If a data site is blocked (curl 000/403 from the proxy), say which one; do not try workarounds.
- send_later check-ins come back to the same session: re-clone only if the clone folder is missing,
  otherwise `git pull --rebase origin main` before working.
