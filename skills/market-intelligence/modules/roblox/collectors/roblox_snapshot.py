#!/usr/bin/env python3
"""Fetch a timestamped public-data snapshot of Roblox experiences.

Uses only unauthenticated, first-party Roblox web endpoints (verified 2026-11-27,
see ../sources.md). Writes the core mi-metrics/1 schema: every metric carries the
URL it came from and the UTC time it was fetched, so findings built on it can be
tagged [V] and cited, and scripts/diff_metrics.py can compare two runs.
Standard library only.

Examples:
  python roblox_snapshot.py --place 920587237 --out snap.json
  python roblox_snapshot.py --url https://www.roblox.com/games/920587237/Adopt-Me --markdown
  python roblox_snapshot.py --search "tag" --search-limit 10 --out tag.json --markdown
  python roblox_snapshot.py --universe 383310974 --badges 20 --servers 3

Exit codes: 0 ok, 1 nothing could be fetched, 2 bad arguments.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone

VERSION = "1.1.0"
UA = "market-intelligence-toolkit/1.0 (public market research script)"
# Roblox web APIs answer 429 when hit quickly; 0.35 s between calls stays well
# under the limits observed while building this script.
DELAY_S = 0.35
TIMEOUT_S = 20
RETRIES = 3

GAMES = "https://games.roblox.com/v1/games?universeIds={ids}"
VOTES = "https://games.roblox.com/v1/games/votes?universeIds={ids}"
FAVS = "https://games.roblox.com/v1/games/{uid}/favorites/count"
PLACE_TO_UNIVERSE = "https://apis.roblox.com/universes/v1/places/{pid}/universe"
PASSES = "https://apis.roblox.com/game-passes/v1/universes/{uid}/game-passes?passView=Full&pageSize=100{tok}"
BADGES = "https://badges.roblox.com/v1/universes/{uid}/badges?limit=100&sortOrder=Asc{cur}"
SERVERS = "https://games.roblox.com/v1/games/{pid}/servers/Public?limit=100&sortOrder=Desc{cur}"
SEARCH = "https://apis.roblox.com/search-api/omni-search?searchQuery={q}&sessionId={sid}&pageType=all"
GAME_PAGE = "https://www.roblox.com/games/{pid}"

_last_call = 0.0
# counter = cumulative, grows over time (per-day rates are meaningful); level = point reading.
METRIC_KINDS = {"visits": "counter", "favorites": "counter", "up_votes": "counter", "down_votes": "counter",
                "ccu": "level", "like_ratio": "level", "favorites_per_1k_visits": "level", "max_players": "level",
                "days_since_update": "level", "age_days": "level", "game_passes_for_sale": "level",
                "game_pass_min_price": "level", "game_pass_median_price": "level", "game_pass_max_price": "level",
                "top_badge_past_day_awards": "level", "server_sample_avg_fill": "level"}


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def get_json(url: str) -> tuple[dict | None, str | None]:
    """Return (json, error). Retries on 429/5xx with backoff."""
    global _last_call
    err = None
    for attempt in range(RETRIES):
        wait = DELAY_S - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
                return json.loads(r.read().decode("utf-8")), None
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}"
            if e.code == 429:
                # The public-servers endpoint throttles hard (429 seen after ~10 calls on 2026-11-27);
                # honour Retry-After when sent, otherwise wait 5 s, 10 s, 15 s.
                ra = e.headers.get("Retry-After") if e.headers else None
                time.sleep(float(ra) if ra and ra.isdigit() else 5 * (attempt + 1))
                continue
            if e.code >= 500:
                time.sleep(2 ** attempt * 1.5)
                continue
            return None, err
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            err = f"{type(e).__name__}: {e}"
            time.sleep(2 ** attempt)
    return None, err


def place_from_url(url: str) -> int | None:
    m = re.search(r"/games/(\d+)", url)
    return int(m.group(1)) if m else None


def resolve_universe(pid: int, errors: list) -> int | None:
    url = PLACE_TO_UNIVERSE.format(pid=pid)
    data, err = get_json(url)
    if data and data.get("universeId"):
        return int(data["universeId"])
    errors.append({"step": "place_to_universe", "place_id": pid, "url": url, "error": err or "no universeId"})
    return None


def search_universes(query: str, limit: int, errors: list) -> tuple[list[int], dict]:
    url = SEARCH.format(q=urllib.parse.quote(query), sid=uuid.uuid4())
    data, err = get_json(url)
    meta = {"query": query, "url": url, "fetched_at": now(), "results": []}
    if not data:
        errors.append({"step": "search", "url": url, "error": err})
        return [], meta
    ids: list[int] = []
    for group in data.get("searchResults", []):
        if group.get("contentGroupType") != "Game":
            continue
        for c in group.get("contents", []):
            if c.get("universeId") and len(ids) < limit:
                ids.append(int(c["universeId"]))
                meta["results"].append({
                    "universe_id": c["universeId"], "name": c.get("name"),
                    "player_count": c.get("playerCount"), "is_sponsored": c.get("isSponsored"),
                })
    return ids, meta


def paged(url_fmt: str, key: str, token_param: str, max_pages: int, **fmt) -> tuple[list, list[str], str | None]:
    """Generic pager. Returns (items, urls_used, error)."""
    items, urls, token = [], [], None
    for _ in range(max_pages):
        tok = f"&{token_param}={urllib.parse.quote(token)}" if token else ""
        url = url_fmt.format(tok=tok, cur=tok, **fmt)
        urls.append(url)
        data, err = get_json(url)
        if not data:
            return items, urls, err
        items.extend(data.get(key, []))
        token = data.get("nextPageToken") or data.get("nextPageCursor")
        if not token:
            break
    return items, urls, None


def chunks(seq: list, n: int):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def snapshot(universe_ids: list[int], badges_n: int, server_pages: int, passes: bool) -> tuple[list, list]:
    errors: list = []
    games: dict[int, dict] = {}
    for part in chunks(universe_ids, 50):
        ids = ",".join(map(str, part))
        gurl, vurl = GAMES.format(ids=ids), VOTES.format(ids=ids)
        gdata, gerr = get_json(gurl)
        t = now()
        if not gdata:
            errors.append({"step": "games", "url": gurl, "error": gerr})
            continue
        for g in gdata.get("data", []):
            uid = int(g["id"])
            games[uid] = {
                "universe_id": uid,
                "root_place_id": g.get("rootPlaceId"),
                "name": g.get("name"),
                "game_url": GAME_PAGE.format(pid=g.get("rootPlaceId")),
                "creator": (g.get("creator") or {}).get("name"),
                "creator_type": (g.get("creator") or {}).get("type"),
                "creator_verified": (g.get("creator") or {}).get("hasVerifiedBadge"),
                "genre_l1": g.get("genre_l1"), "genre_l2": g.get("genre_l2"),
                "created": g.get("created"), "updated": g.get("updated"),
                "playing": g.get("playing"), "visits": g.get("visits"),
                "favorites": g.get("favoritedCount"), "max_players": g.get("maxPlayers"),
                "price": g.get("price"), "private_servers_allowed": g.get("createVipServersAllowed"),
                "sources": {"core": {"url": gurl, "fetched_at": t}},
            }
        vdata, verr = get_json(vurl)
        t = now()
        if not vdata:
            errors.append({"step": "votes", "url": vurl, "error": verr})
        else:
            for v in vdata.get("data", []):
                g = games.get(int(v["id"]))
                if g is None:
                    continue
                up, down = v.get("upVotes") or 0, v.get("downVotes") or 0
                g["up_votes"], g["down_votes"] = up, down
                g["like_ratio"] = round(up / (up + down), 4) if up + down else None
                g["sources"]["votes"] = {"url": vurl, "fetched_at": t}

    for uid, g in games.items():
        if g.get("favorites") is None:
            furl = FAVS.format(uid=uid)
            fdata, ferr = get_json(furl)
            if fdata:
                g["favorites"] = fdata.get("favoritesCount")
                g["sources"]["favorites"] = {"url": furl, "fetched_at": now()}
            else:
                errors.append({"step": "favorites", "universe_id": uid, "url": furl, "error": ferr})
        if g.get("visits"):
            g["favorites_per_1k_visits"] = round((g.get("favorites") or 0) / g["visits"] * 1000, 2)

        if passes:
            items, urls, err = paged(PASSES, "gamePasses", "pageToken", 5, uid=uid)
            if err and not items:
                errors.append({"step": "game_passes", "universe_id": uid, "url": urls[-1], "error": err})
            g["game_passes"] = [{
                "id": p.get("id"), "name": p.get("displayName") or p.get("name"),
                "price": p.get("price"), "for_sale": p.get("isForSale"),
                "created": p.get("created"), "updated": p.get("updated"),
            } for p in items]
            priced = [p["price"] for p in g["game_passes"] if p["for_sale"] and p["price"]]
            g["game_pass_summary"] = {
                "total": len(items), "for_sale": len(priced),
                "min_price": min(priced) if priced else None,
                "max_price": max(priced) if priced else None,
                "median_price": sorted(priced)[len(priced) // 2] if priced else None,
            }
            g["sources"]["game_passes"] = {"url": urls[0] if urls else None, "fetched_at": now()}

        if badges_n > 0:
            items, urls, err = paged(BADGES, "data", "cursor", max(1, badges_n // 100 + 1), uid=uid)
            if err and not items:
                errors.append({"step": "badges", "universe_id": uid, "url": urls[-1], "error": err})
            rows = [{
                "id": b.get("id"), "name": b.get("displayName") or b.get("name"),
                "enabled": b.get("enabled"), "created": b.get("created"),
                "awarded": (b.get("statistics") or {}).get("awardedCount"),
                "past_day": (b.get("statistics") or {}).get("pastDayAwardedCount"),
                "win_rate_pct": (b.get("statistics") or {}).get("winRatePercentage"),
            } for b in items]
            rows.sort(key=lambda r: r["awarded"] or 0, reverse=True)
            g["badges"] = {"fetched": len(rows), "top": rows[:badges_n]}
            g["sources"]["badges"] = {"url": urls[0] if urls else None, "fetched_at": now()}

        if server_pages > 0 and g.get("root_place_id"):
            items, urls, err = paged(SERVERS, "data", "cursor", server_pages, pid=g["root_place_id"])
            if err and not items:
                errors.append({"step": "servers", "universe_id": uid, "url": urls[-1] if urls else None, "error": err})
            if items:
                playing = [s.get("playing") or 0 for s in items]
                cap = [s.get("maxPlayers") or 0 for s in items]
                g["server_sample"] = {
                    "servers_sampled": len(items),
                    "players_in_sample": sum(playing),
                    "avg_fill": round(sum(playing) / sum(cap), 3) if sum(cap) else None,
                    "note": "Partial sample sorted by player count; not a full server census.",
                }
                g["sources"]["servers"] = {"url": urls[0], "fetched_at": now()}
    order = [u for u in universe_ids if u in games]
    return [games[u] for u in order], errors


def fmt_int(v) -> str:
    return f"{v:,}" if isinstance(v, int) else ("—" if v is None else str(v))


def days_since(iso: str | None, ref: str) -> int | None:
    if not iso:
        return None
    a = datetime.fromisoformat(iso.replace("Z", "+00:00")[:19] + "+00:00")
    b = datetime.fromisoformat(ref.replace("Z", "+00:00"))
    return (b - a).days


def to_entity(g: dict, collected_at: str) -> dict:
    """Flatten one game into the core mi-metrics/1 entity shape."""
    src = g["sources"]
    core, votes = src.get("core"), src.get("votes")
    ps = g.get("game_pass_summary") or {}
    badges = (g.get("badges") or {}).get("top") or []
    ss = g.get("server_sample") or {}
    metrics = {
        "ccu": g.get("playing"), "visits": g.get("visits"), "favorites": g.get("favorites"),
        "up_votes": g.get("up_votes"), "down_votes": g.get("down_votes"), "like_ratio": g.get("like_ratio"),
        "favorites_per_1k_visits": g.get("favorites_per_1k_visits"), "max_players": g.get("max_players"),
        "days_since_update": days_since(g.get("updated"), collected_at),
        "age_days": days_since(g.get("created"), collected_at),
        "game_passes_for_sale": ps.get("for_sale"), "game_pass_min_price": ps.get("min_price"),
        "game_pass_median_price": ps.get("median_price"), "game_pass_max_price": ps.get("max_price"),
        "top_badge_past_day_awards": badges[0]["past_day"] if badges else None,
        "server_sample_avg_fill": ss.get("avg_fill"),
    }
    where = {"ccu": core, "visits": core, "favorites": src.get("favorites", core), "up_votes": votes,
             "down_votes": votes, "like_ratio": votes, "favorites_per_1k_visits": core, "max_players": core,
             "days_since_update": core, "age_days": core, "game_passes_for_sale": src.get("game_passes"),
             "game_pass_min_price": src.get("game_passes"), "game_pass_median_price": src.get("game_passes"),
             "game_pass_max_price": src.get("game_passes"), "top_badge_past_day_awards": src.get("badges"),
             "server_sample_avg_fill": src.get("servers")}
    metrics = {k: v for k, v in metrics.items() if v is not None}
    details = {k: g.get(k) for k in ("root_place_id", "creator", "creator_type", "creator_verified", "genre_l1",
                                     "genre_l2", "created", "updated", "price", "private_servers_allowed",
                                     "game_passes", "badges", "server_sample")}
    return {"id": str(g["universe_id"]), "name": g["name"], "url": g["game_url"], "metrics": metrics,
            "details": details, "sources": {k: where[k] for k in metrics if where.get(k)}}


def markdown(snap: dict) -> str:
    lines = [f"Collected {snap['collected_at']} (UTC) by {snap['collector']}. All values [V] from first-party "
             "Roblox endpoints; CCU is a point-in-time reading, not an average.", "",
             "| Game | Genre | CCU now | Visits | Favorites | Fav/1k visits | Like % | Days since update | Passes for sale (min–max R$) |",
             "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for e in snap["entities"]:
        m, d = e["metrics"], e["details"]
        lr = f"{m['like_ratio']*100:.1f}" if m.get("like_ratio") is not None else "—"
        pr = (f"{m.get('game_passes_for_sale', 0)} ({fmt_int(m.get('game_pass_min_price'))}–"
              f"{fmt_int(m.get('game_pass_max_price'))})") if "game_passes_for_sale" in m else "—"
        genre = " / ".join(x for x in (d.get("genre_l1"), d.get("genre_l2")) if x) or "—"
        lines.append(f"| [{e['name']}]({e['url']}) | {genre} | {fmt_int(m.get('ccu'))} | {fmt_int(m.get('visits'))} | "
                     f"{fmt_int(m.get('favorites'))} | {m.get('favorites_per_1k_visits', '—')} | {lr} | "
                     f"{fmt_int(m.get('days_since_update'))} | {pr} |")
    if snap.get("errors"):
        lines += ["", f"{len(snap['errors'])} fetch error(s) — see `errors` in the JSON; treat missing cells as [?]."]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--place", type=int, action="append", default=[], help="Place ID (repeatable)")
    ap.add_argument("--universe", type=int, action="append", default=[], help="Universe ID (repeatable)")
    ap.add_argument("--url", action="append", default=[], help="roblox.com/games/<placeId>/... URL (repeatable)")
    ap.add_argument("--search", help="Roblox search query; adds the top results")
    ap.add_argument("--search-limit", type=int, default=10)
    ap.add_argument("--badges", type=int, default=10, help="Top-N badges by award count (0 = skip)")
    ap.add_argument("--servers", type=int, default=0, help="Pages of public servers to sample (0 = skip)")
    ap.add_argument("--no-passes", action="store_true", help="Skip game pass listing")
    ap.add_argument("--out", help="Write JSON snapshot here")
    ap.add_argument("--markdown", action="store_true", help="Print a Markdown summary table")
    ap.add_argument("--version", action="version", version=VERSION)
    a = ap.parse_args()

    errors: list = []
    places = list(a.place) + [p for p in (place_from_url(u) for u in a.url) if p]
    if len(a.url) != len([u for u in a.url if place_from_url(u)]):
        print("warning: some --url values had no /games/<id>/ part", file=sys.stderr)
    uids = list(a.universe)
    for pid in places:
        uid = resolve_universe(pid, errors)
        if uid:
            uids.append(uid)
    search_meta = None
    if a.search:
        found, search_meta = search_universes(a.search, a.search_limit, errors)
        uids.extend(found)
    uids = list(dict.fromkeys(uids))
    if not uids:
        print("error: no experiences to fetch (give --place, --universe, --url or --search)", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        return 2 if not errors else 1

    started = now()
    games, gerr = snapshot(uids, a.badges, a.servers, not a.no_passes)
    errors.extend(gerr)
    snap = {"schema": "mi-metrics/1", "module": "roblox", "collector": f"roblox_snapshot.py {VERSION}",
            "collected_at": started, "search": search_meta, "metric_kinds": METRIC_KINDS,
            "entities": [to_entity(g, started) for g in games], "errors": errors}
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(snap, f, ensure_ascii=False, indent=2)
        print(f"wrote {a.out}: {len(games)} game(s), {len(errors)} error(s)", file=sys.stderr)
    if a.markdown or not a.out:
        sys.stdout.reconfigure(encoding="utf-8")
        print(markdown(snap) if a.markdown else json.dumps(snap, ensure_ascii=False, indent=2))
    return 0 if snap["entities"] else 1


if __name__ == "__main__":
    sys.exit(main())
