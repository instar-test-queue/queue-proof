import datetime, json, os, pathlib, subprocess, time

def timestamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

event = json.loads(pathlib.Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
kind = os.environ["GITHUB_EVENT_NAME"]
sha = os.environ["GITHUB_SHA"]
actual = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
if kind == "merge_group":
    group = event["merge_group"]
    base, expected = group["base_sha"], group["head_sha"]
else:
    if kind != "pull_request":
        raise SystemExit("Unexpected event")
    base, expected = event["pull_request"]["base"]["sha"], sha
print(json.dumps(dict(event=kind, run=os.environ["GITHUB_RUN_ID"], start=timestamp(),
                      expected=expected, sha=sha, checkout=actual, base=base)), flush=True)
if not actual == sha == expected:
    raise SystemExit("Wrong commit")
parts = sorted(pathlib.Path(".").glob("part-*.txt"))
values = [p.read_text().strip() for p in parts]
print("Files", [p.name for p in parts], flush=True)
time.sleep(60)
ok = bool(values) and all(v in ("ok", "fail-in-queue") for v in values)
if kind == "merge_group" and "fail-in-queue" in values:
    ok = False
print(json.dumps(dict(end=timestamp(), passed=ok)), flush=True)
raise SystemExit(0 if ok else 1)
