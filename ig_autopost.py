#!/usr/bin/env python3
"""
ig_autopost.py - post coded Reels to Instagram with the official API, then pull
their stats so the next batch can copy what worked.  Python 3.9+, no pip installs.

  python ig_autopost.py check                 test the token, show each account + its posting quota
  python ig_autopost.py post [--count 1]      post the next unposted video(s) for every account
  python ig_autopost.py run --per-day 6       stay running: post on each account's schedule, 10am-10pm, stats nightly
  python ig_autopost.py stats                 pull views/watch time/shares/saves into stats files + print what's winning
  python ig_autopost.py cloud --per-day 6     one pass for a scheduler (GitHub Actions): post whatever is due right now

Add --account NAME to post/stats to do just one page. Add --trial to post/run to publish as Trial Reels
(shown to non-followers first; graduates automatically if it performs well).
The token lives in config.json. The pages, their video folders and posts per day live in accounts.json.
"""
import argparse, csv, datetime as dt, functools, http.server, json, os, re, shutil, subprocess, sys
import threading, time, urllib.error, urllib.parse, urllib.request

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(HERE, "config.json")
ACCOUNTS_PATH = os.path.join(HERE, "accounts.json")
IG_HOST = "https://graph.instagram.com"     # tokens from "API setup with Instagram login" (IGAA...)
FB_HOST = "https://graph.facebook.com"      # tokens from Facebook Login for Business / Unified login (EAA...)
TOKEN_DROP = "dailystories-token"           # file the setup page saves to Downloads; merged into config.json
METRICS = ["views", "reach", "likes", "comments", "shares", "saved", "total_interactions",
           "ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "reels_skip_rate"]
VARIANT_KEYS = ["format", "activity", "ending", "hook"]


def find_cloudflared(cfg):
    local = os.path.join(HERE, "tools", "cloudflared.exe")
    return cfg.get("cloudflared_path") or (local if os.path.exists(local) else None) or shutil.which("cloudflared")


# ------------------------------------------------------------------ config / io
def load_json(path, default):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def fb_token(cfg):
    return str(cfg.get("access_token", "")).startswith("EAA")


def host(cfg):
    return FB_HOST if fb_token(cfg) else IG_HOST


def token_search_dirs():
    """Everywhere a browser download could have landed: the usual Downloads folders, the Desktop,
    this folder, and the root (plus any *download* folder) of every drive, e.g. B:\\Downloads."""
    home = os.path.expanduser("~")
    dirs = [os.path.join(home, "Downloads"), os.path.join(home, "OneDrive", "Downloads"),
            os.path.join(home, "Desktop"), os.path.join(home, "OneDrive", "Desktop"),
            os.path.join(home, "Documents"), HERE]
    if os.name == "nt":
        for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            root = f"{letter}:\\"
            if not os.path.isdir(root):
                continue
            dirs.append(root)
            try:
                dirs += [os.path.join(root, d) for d in os.listdir(root)
                         if "download" in d.lower() and os.path.isdir(os.path.join(root, d))]
            except OSError:
                pass
    seen, out = set(), []
    for d in dirs:
        k = os.path.normcase(os.path.abspath(d))
        if k not in seen and os.path.isdir(d):
            seen.add(k)
            out.append(d)
    return out


def absorb_downloaded_token():
    """The Meta setup page saves the token as dailystories-token.json so it never has to be
    copy-pasted. Move it into config.json and delete the download."""
    paths = []
    for d in token_search_dirs():
        try:
            paths += [os.path.join(d, f) for f in os.listdir(d) if f.startswith(TOKEN_DROP) and f.endswith(".json")]
        except OSError:
            pass
    if not paths:
        return
    paths.sort(key=os.path.getmtime)
    full = load_json(CFG_PATH, {})
    got = False
    for path in paths:  # newest last, so it wins
        try:
            data = load_json(path, {})
            if str(data.get("access_token", "")).startswith(("EAA", "IG")):
                full.update({k: v for k, v in data.items() if v})
                got = True
            os.remove(path)
            print(f"Picked up the access token from {path}")
        except Exception as e:
            print(f"Couldn't read {path}: {e}")
    if got:
        save_json(CFG_PATH, full)
        print("Saved the new access token in config.json.")


def load_cfg():
    absorb_downloaded_token()
    cfg = load_json(CFG_PATH, None)
    if not cfg or not cfg.get("access_token") or "PASTE" in cfg.get("access_token", ""):
        sys.exit("STOPPED: no access token yet.\n"
                 "Search your PC for a file called dailystories-token.json (type it in the File Explorer search box),\n"
                 "drag it into this folder, then double-click this file again.\n"
                 "Looked in: " + "; ".join(token_search_dirs()))
    cfg.setdefault("api_version", "v25.0")
    cfg.setdefault("public_base_url", "")
    cfg.setdefault("cloudflared_path", "")
    cfg.setdefault("thumb_offset_ms", 1000)
    return cfg


def load_accounts(cfg, only=None):
    """Each page gets its own videos folder, posted list and stats file. Without accounts.json this is
    the original single page: videos/, posted.json, stats.csv."""
    data = load_json(ACCOUNTS_PATH, {}).get("accounts") or [{"name": cfg.get("username") or "main"}]
    out = []
    for i, a in enumerate(data):
        a = dict(a)
        main = i == 0
        slug = re.sub(r"[^a-z0-9]+", "_", a["name"].lower()).strip("_")
        a.setdefault("videos", "videos" if main else f"videos_{slug}")
        a["videos_dir"] = os.path.join(HERE, a["videos"])
        a["posted_path"] = os.path.join(HERE, a.get("posted") or ("posted.json" if main else f"posted_{slug}.json"))
        a["stats_path"] = os.path.join(HERE, a.get("stats") or ("stats.csv" if main else f"stats_{slug}.csv"))
        a["main"] = main
        if only and only.lower().lstrip("@") not in (a["name"].lower(), slug):
            continue
        out.append(a)
    if only and not out:
        sys.exit(f"No account called {only} in accounts.json.")
    return out


def log(msg):
    print(f"[{dt.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}", flush=True)


# ------------------------------------------------------------------ api
class ApiError(Exception):
    pass


def api(cfg, method, path, params=None, versioned=True, timeout=60):
    params = dict(params or {})
    params["access_token"] = cfg["access_token"]
    url = f"{host(cfg)}/{cfg['api_version']}/{path}" if versioned else f"{host(cfg)}/{path}"
    data = None
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            err = json.loads(body).get("error", {})
            msg = f"{err.get('message')} (code {err.get('code')}, subcode {err.get('error_subcode')})"
        except Exception:
            msg = body[:400]
        raise ApiError(f"{method} {path}: {msg}") from None


def maybe_refresh_token(cfg):
    """Instagram-login tokens last 60 days; refresh once a week so it never expires while in use.
    System-user tokens (EAA...) never expire, so there's nothing to do."""
    if fb_token(cfg):
        return
    saved = cfg.get("token_refreshed_at")
    if saved and time.time() - saved < 7 * 86400:
        return
    try:
        r = api(cfg, "GET", "refresh_access_token", {"grant_type": "ig_refresh_token"}, versioned=False)
        cfg["access_token"] = r["access_token"]
        cfg["token_refreshed_at"] = time.time()
        full = load_json(CFG_PATH, {})
        full.update(access_token=cfg["access_token"], token_refreshed_at=cfg["token_refreshed_at"])
        save_json(CFG_PATH, full)
        log(f"Refreshed access token (valid ~{int(r.get('expires_in', 0)) // 86400} more days).")
    except ApiError as e:
        log(f"Token refresh skipped: {e}")


def account(cfg, acct):
    if acct.get("ig_user_id"):
        return str(acct["ig_user_id"])
    if acct["main"] and cfg.get("ig_user_id"):
        acct["ig_user_id"] = str(cfg["ig_user_id"])
        return acct["ig_user_id"]
    if fb_token(cfg):
        sys.exit(f"accounts.json needs ig_user_id for {acct['name']} (the Instagram account id).")
    me = api(cfg, "GET", "me", {"fields": "user_id,username"})
    acct["ig_user_id"] = str(me["user_id"])
    return acct["ig_user_id"]


def quota(cfg, acct):
    ig = account(cfg, acct)
    r = api(cfg, "GET", f"{ig}/content_publishing_limit", {"fields": "quota_usage,config"})
    d = (r.get("data") or [{}])[0]
    return d.get("quota_usage", 0), (d.get("config") or {}).get("quota_total", 50)


# ------------------------------------------------------------------ public URL for the video file
class Tunnel:
    """Serves videos/ on localhost and exposes it through a free Cloudflare quick tunnel,
    because Instagram's API fetches the video from a public URL. Only open while posting."""

    def __init__(self, cfg, folder):
        self.cfg, self.folder = cfg, folder
        self.base = cfg.get("public_base_url", "").rstrip("/")
        self.proc = self.httpd = None

    def __enter__(self):
        if self.base:
            return self
        exe = find_cloudflared(self.cfg)
        if not exe:
            sys.exit("cloudflared isn't installed. Run:  winget install --id Cloudflare.cloudflared\n"
                     "then open a new terminal and try again (or set public_base_url in config.json).")
        handler = functools.partial(_QuietHandler, directory=self.folder)
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.proc = subprocess.Popen([exe, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{port}"],
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        found = {}

        def reader():
            for line in self.proc.stdout:
                m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", line)
                if m and "url" not in found:
                    found["url"] = m.group(0)
        threading.Thread(target=reader, daemon=True).start()
        t0 = time.time()
        while "url" not in found and time.time() - t0 < 45:
            time.sleep(0.5)
        if "url" not in found:
            self.__exit__()
            sys.exit("Couldn't start the Cloudflare tunnel. Check your internet connection and try again.")
        self.base = found["url"]
        log(f"Temporary public link open: {self.base}")
        return self

    def url_for(self, filename):
        url = f"{self.base}/{urllib.parse.quote(filename)}"
        t0 = time.time()
        while time.time() - t0 < 90:  # wait for the tunnel's DNS to come up
            try:
                req = urllib.request.Request(url, headers={"Range": "bytes=0-0", "User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    if r.status in (200, 206):
                        return url
            except Exception:
                time.sleep(3)
        raise RuntimeError(f"{url} never became reachable")

    def __exit__(self, *a):
        if self.proc:
            self.proc.terminate()
        if self.httpd:
            self.httpd.shutdown()


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


# ------------------------------------------------------------------ posting
# In the cloud (GitHub Actions) the mp4s live on a separate branch, VIDEO_REF, so the main branch stays small.
# Each video is downloaded only when it's about to be posted.
VIDEO_REF = os.environ.get("VIDEO_REF", "")
GH_REPO = os.environ.get("GITHUB_REPOSITORY", "")
GH_API = os.environ.get("GITHUB_API_URL", "https://api.github.com")
RAW_BASE = os.environ.get("RAW_BASE", "https://raw.githubusercontent.com")
_REMOTE = None


def remote_files():
    global _REMOTE
    if _REMOTE is None:
        _REMOTE = set()
        if VIDEO_REF and GH_REPO:
            req = urllib.request.Request(
                f"{GH_API}/repos/{GH_REPO}/git/trees/{urllib.parse.quote(VIDEO_REF)}?recursive=1",
                headers={"Accept": "application/vnd.github+json",
                         **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {})})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    _REMOTE = {t["path"] for t in json.loads(r.read().decode()).get("tree", []) if t.get("type") == "blob"}
            except Exception as e:
                log(f"Couldn't list the {VIDEO_REF} branch: {e}")
    return _REMOTE


def video_path(acct, item):
    path = os.path.join(acct["videos_dir"], item["file"])
    rel = f"{acct['videos']}/{item['file']}"
    if not os.path.exists(path) and rel in remote_files():
        os.makedirs(acct["videos_dir"], exist_ok=True)
        url = f"{RAW_BASE}/{GH_REPO}/{urllib.parse.quote(VIDEO_REF)}/{urllib.parse.quote(rel)}"
        with urllib.request.urlopen(url, timeout=300) as r, open(path + ".tmp", "wb") as f:
            shutil.copyfileobj(r, f)
        os.replace(path + ".tmp", path)
    return path


def queue(acct):
    man = load_json(os.path.join(acct["videos_dir"], "manifest.json"), [])
    done = {p["id"] for p in load_json(acct["posted_path"], [])}
    return [m for m in man if m["id"] not in done and not m.get("skip")
            and (os.path.exists(os.path.join(acct["videos_dir"], m["file"]))
                 or f"{acct['videos']}/{m['file']}" in remote_files())]


def _first_line(text):
    return (text or "").strip().split("\n")[0].strip().lower()


def sync_existing(cfg, acct):
    """Videos can also go out another way (scheduled in Upload-Post, posted by hand in the app).
    Match the account's posts to the manifest by caption so nothing gets posted twice."""
    ig = account(cfg, acct)
    try:
        r = api(cfg, "GET", f"{ig}/media", {"fields": "id,caption,permalink,timestamp", "limit": 100})
    except ApiError as e:
        log(f"Couldn't list existing posts on {acct['name']}: {e}")
        return
    man = load_json(os.path.join(acct["videos_dir"], "manifest.json"), [])
    by_caption = {_first_line(m.get("caption")): m for m in man if m.get("caption")}
    posted = load_json(acct["posted_path"], [])
    have_ids = {p["id"] for p in posted}
    have_media = {p.get("media_id") for p in posted}
    added = 0
    for med in r.get("data", []):
        if med["id"] in have_media:
            continue
        item = by_caption.get(_first_line(med.get("caption")))
        if not item or item["id"] in have_ids:
            continue
        rec = {k: item.get(k) for k in ["id", "file"] + VARIANT_KEYS}
        rec.update(media_id=med["id"], posted_at=med.get("timestamp", ""), permalink=med.get("permalink", ""),
                   trial=False, via="outside")
        posted.append(rec)
        have_ids.add(item["id"])
        added += 1
    if added:
        save_json(acct["posted_path"], posted)
        log(f"Found {added} video(s) already on {acct['name']}; marked them as posted.")


def upload_resumable(cfg, uri, path):
    """Send the file straight from this PC to Meta (Facebook-login tokens only), no public link needed."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        body = f.read()
    req = urllib.request.Request(uri, data=body, method="POST", headers={
        "Authorization": f"OAuth {cfg['access_token']}", "offset": "0", "file_size": str(size),
        "Content-Type": "application/octet-stream"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            res = json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise ApiError(f"upload: {e.read().decode(errors='replace')[:400]}") from None
    if not res.get("success", True):
        raise ApiError(f"upload: {res}")


class SongError(ApiError):
    """The song isn't there. Nothing was published."""


_songs = {}


def find_song(cfg, acct, want):
    """The track in Instagram's own library, as {"audio_id", "title", "display_artist"...}, or SongError."""
    if not fb_token(cfg):
        raise SongError("songs need a Facebook-login token")
    key = (acct["name"], want.get("title"))
    if key not in _songs:
        ig, must, never = account(cfg, acct), [w.lower() for w in want.get("must", [])], [w.lower() for w in want.get("never", [])]
        seen, hit, trouble = [], None, ""
        for i in want.get("ids") or []:                     # an exact sound, by its number
            try:
                a = api(cfg, "GET", str(i), {"user_id": ig})
                if a.get("audio_id") and not hit:
                    hit = a
            except ApiError as e:
                trouble = str(e)
        for q in [] if hit or want.get("ids") else want.get("search") or [want["title"]]:
            try:
                r = api(cfg, "GET", "ig_audio", {"audio_type": "music", "user_id": ig, "search_query": q})
            except ApiError as e:
                trouble = str(e)
                continue
            for a in r.get("audio") or r.get("data") or []:
                name = f"{a.get('title', '')} {a.get('display_artist', '')}"
                seen.append(name.strip())
                if not hit and a.get("audio_id") and all(w in name.lower() for w in must) and not any(w in name.lower() for w in never):
                    hit = a
            if hit:
                break
        _songs[key] = hit or trouble or "not in the list Instagram gives us" + (f" (it offers: {'; '.join(seen[:5])})" if seen else "")
    if isinstance(_songs[key], str):
        raise SongError(f"song \"{want.get('title')}\": {_songs[key]}")
    return _songs[key]


def with_song(cfg, acct, item, params):
    """Adds the song to the settings of a new reel."""
    want = item.get("song")
    if not want:
        return params
    a = find_song(cfg, acct, want)
    params["audio_configuration"] = json.dumps({"audio_id": str(a["audio_id"]), "audio_volume": int(want.get("volume", 30)), "video_volume": 100})
    log(f"Song for {item['id']}: {a.get('title')} - {a.get('display_artist') or a.get('ig_username')}")
    return params


def public_link(acct, item):
    """The video's address in the public videos branch: the way in that Meta documents for reels with a song."""
    repo, ref = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("VIDEO_REF")
    return f"https://raw.githubusercontent.com/{repo}/{ref}/{acct['videos']}/{urllib.parse.quote(item['file'])}" if repo and ref else None


def cmd_song(find=(), ids=()):
    """Only looks: does Instagram offer us the songs that waiting videos ask for? Posts nothing.
    song --find voyage_voyage desireless   lists everything Instagram has for those words
    song --id 123 456                      looks a sound up by its number"""
    cfg = load_cfg()
    if find or ids:
        acct = next(a for a in load_accounts(cfg) if a["main"])
        ig = account(cfg, acct)
        say = lambda a: print("   ", " | ".join(str(a.get(k)) for k in ("title", "display_artist", "ig_username", "duration_in_ms", "audio_type", "audio_id", "id") if a.get(k)))
        for i in ids:
            for more in ({}, {"fields": "title,display_artist,audio_id,duration_in_ms"}):
                try:
                    print(f"id {i} {'with fields' if more else ''}")
                    say(api(cfg, "GET", str(i), {"user_id": ig, **more}))
                except ApiError as e:
                    print("    no:", e)
        for q in find:
            for kind in ("music", "original_sound"):
                try:
                    r = api(cfg, "GET", "ig_audio", {"audio_type": kind, "user_id": ig, "search_query": q.replace("_", " ")})
                    got = r.get("audio") or r.get("data") or []
                    print(f"{kind} for \"{q}\": {len(got)}")
                    for a in got:
                        say(a)
                except ApiError as e:
                    print(f"{kind} for \"{q}\": no: {e}")
        return
    for acct in load_accounts(cfg):
        wants = {w["title"]: w for w in [m.get("song") for m in load_json(os.path.join(acct["videos_dir"], "manifest.json"), [])] if w}
        if acct["main"]:
            wants.setdefault(SERIES_SONG["title"], SERIES_SONG)
        for w in wants.values():
            try:
                a = find_song(cfg, acct, w)
                print(f"@{acct['name']}: SONG FOUND: {a.get('title')} - {a.get('display_artist')}, {int(a.get('duration_in_ms') or 0) / 1000:.0f} s, id {a['audio_id']}")
            except ApiError as e:
                print(f"@{acct['name']}: SONG MISSING - {e}")


# The song of the fried series. Instagram doesn't give posting tools the official track, so it is the upload Narek picked (freestylemusic_hits, 58.58 s).
SERIES_SONG = {"title": "Voyage Voyage (Electro Edit)", "ids": ["2007458242961914"], "volume": 55}


def make_container(cfg, acct, item, tunnel, trial):
    """Hands the video to Instagram and waits until it is ready. Nothing is public yet."""
    ig = account(cfg, acct)
    params = {"media_type": "REELS", "caption": item.get("caption", ""),
              "share_to_feed": "true", "thumb_offset": str(item.get("thumb_offset_ms", cfg["thumb_offset_ms"]))}
    if trial:
        params["trial_params"] = json.dumps({"graduation_strategy": "SS_PERFORMANCE"})
    with_song(cfg, acct, item, params)
    log(f"Uploading {item['id']} to {acct['name']} ...")
    link = public_link(acct, item) if item.get("song") else None
    if link:
        cid = api(cfg, "POST", f"{ig}/media", dict(params, video_url=link), timeout=120)["id"]
    elif tunnel is None:
        params["upload_type"] = "resumable"
        made = api(cfg, "POST", f"{ig}/media", params, timeout=120)
        cid = made["id"]
        uri = made.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{cfg['api_version']}/{cid}"
        upload_resumable(cfg, uri, video_path(acct, item))
    else:
        video_path(acct, item)
        params["video_url"] = tunnel.url_for(item["file"])
        cid = api(cfg, "POST", f"{ig}/media", params, timeout=120)["id"]
    t0 = time.time()
    while True:
        st = api(cfg, "GET", cid, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise ApiError(f"Instagram couldn't process {item['id']}: {st.get('status')}")
        if time.time() - t0 > 600:
            raise ApiError(f"{item['id']} still processing after 10 minutes; try again later")
        time.sleep(15)
    return cid


def post_one(cfg, acct, item, tunnel, trial=False):
    ig = account(cfg, acct)
    try:
        cid = make_container(cfg, acct, item, tunnel, trial)
    except SongError:
        raise
    except ApiError as e:
        if item.get("song"):                                # it isn't public yet, so the next video can safely take its place
            raise SongError(f"Instagram didn't take {item['id']} with its song: {e}") from None
        raise
    mid = api(cfg, "POST", f"{ig}/media_publish", {"creation_id": cid})["id"]
    info = {}
    try:
        info = api(cfg, "GET", mid, {"fields": "permalink,timestamp"})
    except ApiError:
        pass
    rec = {k: item.get(k) for k in ["id", "file"] + VARIANT_KEYS}
    rec.update(media_id=mid, posted_at=info.get("timestamp") or dt.datetime.now(dt.timezone.utc).isoformat(),
               permalink=info.get("permalink", ""), trial=trial)
    posted = load_json(acct["posted_path"], [])
    posted.append(rec)
    save_json(acct["posted_path"], posted)
    log(f"Posted {item['id']} on {acct['name']}  {rec['permalink']}")
    return rec


def post_account(cfg, acct, count, trial):
    sync_existing(cfg, acct)
    used, total = quota(cfg, acct)
    items = []
    for it in queue(acct):                                  # a video whose song isn't available waits; the next one goes
        if len(items) == count:
            break
        try:
            if it.get("song"):
                find_song(cfg, acct, it["song"])
            items.append(it)
        except SongError as e:
            log(f"FAILED to add the song, {it['id']} waits: {e}")
    if not items:
        log(f"Nothing left to post on {acct['name']}. Ask Claude for the next batch.")
        return
    if used + len(items) > total:
        log(f"{acct['name']}: posting quota {used}/{total} used in the last 24h. Skipping for now.")
        return

    def go(tun):
        todo, spare = list(items), [m for m in queue(acct) if m not in items and not m.get("song")]
        while todo:
            it = todo.pop(0)
            try:
                post_one(cfg, acct, it, tun, trial)
            except SongError as e:                              # it waits; the next video without a song goes out instead
                log(f"FAILED to add the song, {it['id']} waits: {e}")
                todo += [spare.pop(0)] if spare else []
            except (ApiError, RuntimeError) as e:
                log(f"FAILED {it['id']} on {acct['name']}: {e}")
    if fb_token(cfg):
        go(None)
    else:
        with Tunnel(cfg, acct["videos_dir"]) as tun:
            go(tun)


def cmd_post(count, trial, only=None, accts=None):
    cfg = load_cfg()
    maybe_refresh_token(cfg)
    for acct in accts or load_accounts(cfg, only):
        try:
            post_account(cfg, acct, count, trial)
        except ApiError as e:
            log(f"{acct['name']}: {e}")


# ------------------------------------------------------------------ stats
def media_insights(cfg, mid):
    try:
        r = api(cfg, "GET", f"{mid}/insights", {"metric": ",".join(METRICS)})
        return {d["name"]: (d.get("values") or [{}])[0].get("value") for d in r.get("data", [])}
    except ApiError:
        out = {}
        for m in METRICS:  # some metrics are still rolling out; take what works
            try:
                r = api(cfg, "GET", f"{mid}/insights", {"metric": m})
                for d in r.get("data", []):
                    out[d["name"]] = (d.get("values") or [{}])[0].get("value")
            except ApiError:
                pass
        return out


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def cmd_stats(quiet=False, only=None):
    cfg = load_cfg()
    maybe_refresh_token(cfg)
    for acct in load_accounts(cfg, only):
        try:
            stats_account(cfg, acct, quiet)
        except ApiError as e:
            log(f"Stats failed for {acct['name']}: {e}")


def stats_account(cfg, acct, quiet):
    sync_existing(cfg, acct)
    posted = load_json(acct["posted_path"], [])
    if not posted:
        log(f"No posts yet on {acct['name']}.")
        return
    now = dt.datetime.now(dt.timezone.utc)
    rows = []
    for p in posted:
        ins = media_insights(cfg, p["media_id"])
        try:
            age = (now - dt.datetime.fromisoformat(p["posted_at"].replace("+0000", "+00:00"))).total_seconds() / 3600
        except Exception:
            age = 0
        row = {k: p.get(k, "") for k in ["id"] + VARIANT_KEYS}
        row.update(hours_live=round(age, 1), **{m: ins.get(m, "") for m in METRICS},
                   permalink=p.get("permalink", ""), trial=p.get("trial", False))
        rows.append(row)
    cols = ["id"] + VARIANT_KEYS + ["hours_live"] + METRICS + ["permalink", "trial"]
    with open(acct["stats_path"], "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    log(f"Saved {acct['stats_path']}")
    if quiet:
        return
    rows.sort(key=lambda r: _num(r["views"]), reverse=True)
    print(f"\n@{acct['name']}: top videos (by views):")
    for r in rows[:10]:
        wt = _num(r["ig_reels_avg_watch_time"]) / 1000
        print(f"  {_num(r['views']):>8.0f} views  {wt:4.1f}s avg watch  {_num(r['shares']):>4.0f} shares  "
              f"{_num(r['saved']):>4.0f} saves   {r['id']}")
    for key in ["format", "activity", "ending", "hook"]:
        groups = {}
        for r in rows:
            groups.setdefault(r[key] or "?", []).append(_num(r["views"]))
        if len(groups) > 1:
            print(f"\nAverage views by {key}:")
            for k, v in sorted(groups.items(), key=lambda kv: -sum(kv[1]) / len(kv[1])):
                print(f"  {sum(v) / len(v):>8.0f}  ({len(v)} videos)  {k}")
    print("\nSend the stats files to Claude (or let Claude read them from this folder) to get the next batch.")


# ------------------------------------------------------------------ scheduler
def day_slots(day, accts, per_day, start_hour, end_hour):
    """(time, account) for one day. The first page uses --per-day; the others use per_day from accounts.json.
    Each page's posts are spread evenly, shifted a little so two pages never post at the same moment."""
    span = (end_hour - start_hour) * 3600
    base = dt.datetime.combine(day, dt.time(start_hour))
    out = []
    for k, a in enumerate(accts):
        n = per_day if a["main"] else int(a.get("per_day") or 2)
        for i in range(n):
            frac = (i + 0.5 + 0.37 * k) / n
            out.append((base + dt.timedelta(seconds=span * min(frac, 0.999)), a))
    return sorted(out, key=lambda x: x[0])


def cmd_run(per_day, start_hour, end_hour, trial):
    cfg = load_cfg()
    accts = load_accounts(cfg)
    plan = ", ".join(f"@{a['name']} {per_day if a['main'] else a.get('per_day') or 2}/day" for a in accts)
    log(f"Running: {plan}, between {start_hour}:00 and {end_hour}:00. Leave this window open.")
    last_stats_day = None
    while True:
        now = dt.datetime.now()
        future = [s for s in day_slots(now.date(), accts, per_day, start_hour, end_hour) if s[0] > now]
        if not future:
            if last_stats_day != now.date():
                try:
                    cmd_stats(quiet=True)
                except Exception as e:
                    log(f"Stats failed: {e}")
                last_stats_day = now.date()
            future = day_slots(now.date() + dt.timedelta(days=1), accts, per_day, start_hour, end_hour)
        nxt, acct = future[0]
        log(f"Next post: @{acct['name']} at {nxt:%a %H:%M}")
        time.sleep(max(1, (nxt - dt.datetime.now()).total_seconds()))
        try:
            cmd_post(1, trial, accts=[a for a in load_accounts(load_cfg()) if a["name"] == acct["name"]])
        except SystemExit as e:
            log(str(e))
        except Exception as e:
            log(f"Post failed: {e}")


CLOUD_STATE = os.path.join(HERE, "cloud_state.json")


def parse_ts(s):
    try:
        t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00").replace("+0000", "+00:00"))
        return t if t.tzinfo else t.astimezone()
    except Exception:
        return None


def cmd_cloud(per_day, start_hour, end_hour, trial):
    """One pass, run every 30 minutes by GitHub Actions: each page posts when its next slot has come.
    Counts what is already on the page today (from any source), so a late or missed run just catches up
    one post at a time, and nothing is ever posted twice."""
    cfg = load_cfg()
    maybe_refresh_token(cfg)
    state = load_json(CLOUD_STATE, {})
    now = dt.datetime.now().astimezone()
    if not state.get("since"):
        state["since"] = now.isoformat(timespec="seconds")
        save_json(CLOUD_STATE, state)
    floor = max(parse_ts(state["since"]) or now, now.replace(hour=0, minute=0, second=0, microsecond=0))
    accts = load_accounts(cfg)
    slots = day_slots(now.date(), accts, per_day, start_hour, end_hour)
    for acct in accts:
        mine = [t.astimezone() for t, a in slots if a["name"] == acct["name"]]
        due = sum(1 for t in mine if floor <= t <= now)
        later = [t for t in mine if t > now]
        nxt = f"next slot {later[0]:%H:%M}" if later else "done for today"
        if not due:
            log(f"{acct['name']}: nothing due yet ({nxt}).")
            continue
        try:
            sync_existing(cfg, acct)
            done = sum(1 for p in load_json(acct["posted_path"], [])
                       if (parse_ts(p.get("posted_at")) or floor) >= floor)
            if done >= due:
                log(f"{acct['name']}: {done}/{due} posted so far today ({nxt}).")
                continue
            post_account(cfg, acct, 1, trial)
        except ApiError as e:
            log(f"{acct['name']}: {e}")
    if now.hour >= end_hour and state.get("stats_day") != str(now.date()):
        cmd_stats(quiet=True)
        state["stats_day"] = str(now.date())
        save_json(CLOUD_STATE, state)


def cmd_check():
    cfg = load_cfg()
    maybe_refresh_token(cfg)
    for acct in load_accounts(cfg):
        try:
            ig = account(cfg, acct)
            name = api(cfg, "GET", ig, {"fields": "username"}).get("username", acct["name"])
            sync_existing(cfg, acct)
            used, total = quota(cfg, acct)
            print(f"Connected to @{name} (id {ig})")
            print(f"  posted through the API in the last 24h: {used}/{total}")
            print(f"  videos waiting in {acct['videos']}: {len(queue(acct))}")
        except (ApiError, SystemExit) as e:
            print(f"@{acct['name']}: NOT WORKING - {e}")
    if fb_token(cfg):
        print("Upload mode: direct from this PC (no tunnel needed)")
    else:
        print("cloudflared:", find_cloudflared(cfg) or "NOT FOUND - run: winget install --id Cloudflare.cloudflared")


class _LogTee:
    """Copies everything the script prints into autopost-log.txt (access tokens blanked out),
    so what happened can be checked later without the window."""
    SECRET = re.compile(r"(EAA[A-Za-z0-9]{20,}|IG[A-Za-z0-9]{40,})")

    def __init__(self, stream, path):
        self.stream, self.path = stream, path

    def write(self, text):
        self.stream.write(text)
        try:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(self.SECRET.sub("[token hidden]", text))
        except OSError:
            pass
        return len(text)

    def flush(self):
        self.stream.flush()

    def __getattr__(self, name):
        return getattr(self.stream, name)


if __name__ == "__main__":
    LOG_PATH = os.path.join(HERE, "autopost-log.txt")
    try:
        if os.path.exists(LOG_PATH) and os.path.getsize(LOG_PATH) > 2_000_000:
            os.replace(LOG_PATH, LOG_PATH + ".old")
    except OSError:
        pass
    sys.stdout, sys.stderr = _LogTee(sys.stdout, LOG_PATH), _LogTee(sys.stderr, LOG_PATH)
    print(f"\n===== {dt.datetime.now():%Y-%m-%d %H:%M:%S}  {' '.join(sys.argv[1:])} =====")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sg = sub.add_parser("song")
    sg.add_argument("--find", nargs="*", default=[])
    sg.add_argument("--id", nargs="*", default=[])
    p = sub.add_parser("post")
    p.add_argument("--count", type=int, default=1)
    p.add_argument("--trial", action="store_true")
    p.add_argument("--account", default=None)
    r = sub.add_parser("run")
    r.add_argument("--per-day", type=int, default=6)
    r.add_argument("--start", type=int, default=10, help="first hour (24h clock)")
    r.add_argument("--end", type=int, default=22, help="last hour (24h clock)")
    r.add_argument("--trial", action="store_true")
    c = sub.add_parser("cloud")
    c.add_argument("--per-day", type=int, default=2)
    c.add_argument("--start", type=int, default=10)
    c.add_argument("--end", type=int, default=22)
    c.add_argument("--trial", action="store_true")
    st = sub.add_parser("stats")
    st.add_argument("--account", default=None)
    a = ap.parse_args()
    if a.cmd == "check":
        cmd_check()
    elif a.cmd == "song":
        cmd_song(a.find, a.id)
    elif a.cmd == "post":
        cmd_post(a.count, a.trial, a.account)
    elif a.cmd == "run":
        cmd_run(a.per_day, a.start, a.end, a.trial)
    elif a.cmd == "cloud":
        cmd_cloud(a.per_day, a.start, a.end, a.trial)
    elif a.cmd == "stats":
        cmd_stats(only=a.account)
