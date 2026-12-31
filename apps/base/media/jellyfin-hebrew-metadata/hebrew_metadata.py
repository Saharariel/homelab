#!/usr/bin/env python3
"""Switch Hebrew-original movies/series in Jellyfin to Hebrew metadata.

Finds Movie/Series items whose OriginalLanguage is "he" or whose OriginalTitle
(from TMDb) contains Hebrew letters, and whose PreferredMetadataLanguage is not yet "he", sets language "he", then re-downloads their metadata (episodes inherit the series'
language). Idempotent: an item is touched once. Images are left unchanged.

Env: JELLYFIN_URL (default http://jellyfin.media.svc.cluster.local:8096),
     JELLYFIN_API_KEY (required), DRY_RUN=true to only list, LIMIT=<n> per run.
"""
import json
import os
import re
import sys
import urllib.request

URL = os.environ.get("JELLYFIN_URL", "http://jellyfin.media.svc.cluster.local:8096").rstrip("/")
KEY = os.environ["JELLYFIN_API_KEY"]
DRY = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")
LIMIT = int(os.environ.get("LIMIT", "50"))
HEBREW = re.compile("[\u05d0-\u05ea]")


def call(method, path, body=None):
    req = urllib.request.Request(
        URL + path,
        data=json.dumps(body).encode() if body is not None else None,
        method=method,
        headers={"Authorization": f'MediaBrowser Token="{KEY}"', "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        return json.loads(data) if data else None


def log(**kw):
    print(json.dumps(kw, ensure_ascii=False), flush=True)


def main():
    users = call("GET", "/Users")
    user = next((u for u in users if u["Policy"].get("IsAdministrator")), users[0])["Id"]
    items = call("GET", "/Items?Recursive=true&IncludeItemTypes=Movie,Series"
                        "&Fields=OriginalTitle,OriginalLanguage,PreferredMetadataLanguage&Limit=100000")["Items"]
    # The list endpoint never returns PreferredMetadataLanguage, so read each
    # Hebrew candidate in full (a few dozen GETs) to stay idempotent.
    cands = [i for i in items if i.get("OriginalLanguage") == "he" or HEBREW.search(i.get("OriginalTitle") or "")]
    todo = []
    for i in cands:
        full = call("GET", f"/Items/{i['Id']}?userId={user}")
        if (full.get("PreferredMetadataLanguage") or "") != "he":
            todo.append((i, full))
    log(event="scan", items=len(items), hebrew=len(cands), to_switch=len(todo), dry_run=DRY)
    failed = 0
    for i, full in todo[:LIMIT]:
        if DRY:
            log(event="would_switch", id=i["Id"], type=i["Type"], name=i["Name"], original=i.get("OriginalTitle"))
            continue
        try:
            full["PreferredMetadataLanguage"] = "he"
            call("POST", f"/Items/{i['Id']}", full)
            call("POST", f"/Items/{i['Id']}/Refresh?MetadataRefreshMode=FullRefresh"
                         "&ImageRefreshMode=Default&ReplaceAllMetadata=true&ReplaceAllImages=false"
                         "&RegenerateTrickplay=false")
            log(event="switched", id=i["Id"], type=i["Type"], name=i["Name"], original=i.get("OriginalTitle"))
        except Exception as e:  # keep going; the next run retries
            failed += 1
            log(event="error", id=i["Id"], name=i["Name"], error=str(e)[:200])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
