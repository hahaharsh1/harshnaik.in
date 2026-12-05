#!/usr/bin/env python3
"""Fetch free RSS feeds and write news.json for the Sports and Money pages,
plus NBA box scores and cricket scorecards for today and yesterday from ESPN's public JSON.

No API keys, standard library only. Run daily (see .github/workflows/news.yml).
Keeps a rolling 7-day window: items from the previous news.json are merged in,
so funding deals build up over the week even on quiet days.
"""
import datetime as dt
import email.utils
import html
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "news.json")
UA = {"User-Agent": "Mozilla/5.0 (compatible; harsh-site-news/1.0)"}
NS = {"content": "http://purl.org/rss/1.0/modules/content/"}
DAYS = 7
NOW = dt.datetime.now(dt.timezone.utc)
INR_PER_USD = 90.0  # rough, only used to convert crore amounts

SPORT_FEEDS = {
    "nba": [("ESPN", "https://www.espn.com/espn/rss/nba/news")],
    "cricket": [("BBC Sport", "https://feeds.bbci.co.uk/sport/cricket/rss.xml")],
    "f1": [("Autosport", "https://www.autosport.com/rss/f1/news/"),
           ("BBC Sport", "https://feeds.bbci.co.uk/sport/formula1/rss.xml")],
}
INDIA_FEEDS = ["https://inc42.com/buzz/feed/", "https://inc42.com/feed/"]
GLOBAL_FEEDS = ["https://techcrunch.com/category/fundraising/feed/",
                "https://techcrunch.com/tag/funding/feed/",
                "https://techcrunch.com/category/startups/feed/"]
FUN = {"nba": ["SWISH", "DUNK", "BANG", "ICE"], "cricket": ["HOWZAT", "SIX", "FOUR", "OUT"],
       "f1": ["VROOM", "DRS", "PIT", "GRID"]}
PER_SPORT, PER_MARKET = 8, 15


def fetch(url):
    try:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
        # some feeds use HTML entities that XML does not define
        txt = raw.decode("utf-8", "replace")
        txt = re.sub(r"&(?!(amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)(\w+);",
                     lambda m: html.unescape(m.group(0)).replace("&", "&amp;"), txt)
        return ET.fromstring(txt).findall(".//item")
    except Exception as e:  # one broken feed must not stop the rest
        print("feed failed:", url, e, file=sys.stderr)
        return []


def clean(s, n=None):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    if n and len(s) > n:
        s = s[: n - 1].rsplit(" ", 1)[0] + "…"
    return s


def when(item):
    d = item.findtext("pubDate")
    try:
        return email.utils.parsedate_to_datetime(d).astimezone(dt.timezone.utc)
    except Exception:
        return NOW


def fresh(t):
    return (NOW - t).days < DAYS


def short_date(t):
    return f"{t.day} {t.strftime('%b')}"


# ---------- sports ----------
def big_for(title, sport, i):
    m = re.search(r"\b(\d{2,3})\s?[-–]\s?(\d{2,3})\b", title)
    if m:
        return m.group(1)
    m = re.search(r"\b(\d{1,3})\b", title)
    if m:
        return m.group(1)
    if sport == "f1" and re.search(r"\bpole\b", title, re.I):
        return "P1"
    if re.search(r"\bwins?\b|\bvictory\b|\bbeat", title, re.I):
        return "WIN"
    return FUN[sport][i % 4]


def sports():
    out = {}
    for sport, feeds in SPORT_FEEDS.items():
        seen, items = set(), []
        for src, url in feeds:
            for it in fetch(url):
                title = clean(it.findtext("title"))
                link = (it.findtext("link") or "").strip()
                t = when(it)
                key = re.sub(r"\W+", "", title.lower())[:40]
                if not title or not link.startswith("https://") or key in seen or not fresh(t):
                    continue
                # skip "how to watch" style filler
                if re.search(r"how to (follow|watch)|live (stream|blog)|podcast|quiz", title, re.I):
                    continue
                seen.add(key)
                items.append((t, title, clean(it.findtext("description"), 220), src, link))
        items.sort(key=lambda x: x[0], reverse=True)
        out[sport] = [[big_for(ti, sport, i), clean(ti, 90), d or ti, f"{s} · {short_date(t)}", l, t.isoformat()]
                      for i, (t, ti, d, s, l) in enumerate(items[:PER_SPORT])]
    return out


# ---------- funding ----------
ROUND = r"(Pre-Seed|Pre-Series [A-H]|Seed|Series [A-H]\d?|Bridge|Growth|Debt)"


def usd_mn(num, unit):
    v = float(num.replace(",", ""))
    u = unit.lower()
    if u in ("b", "bn", "billion"):
        return v * 1000
    if u in ("cr", "crore"):
        return round(v * 10 / INR_PER_USD, 1)
    return v


AMT = r"(?:\$|USD\s?)(\d[\d,]*(?:\.\d+)?)\s?(Mn|M|million|Bn|B|billion)\b|(?:₹|Rs\.?\s?|INR\s?)(\d[\d,]*(?:\.\d+)?)\s?(Cr|crore)\b"


def amount(text):
    m = re.search(AMT, text, re.I)
    if not m:
        return None
    return usd_mn(m.group(1), m.group(2)) if m.group(1) else usd_mn(m.group(3), m.group(4))


def lead_of(text):
    m = re.search(r"led by ([A-Z][\w&.'’\- ]{2,60}?)(?=,| and | with |\.|;|$)", text)
    return clean(m.group(1)).rstrip(".") if m else "Undisclosed"


def round_of(text):
    m = re.search(ROUND, text, re.I)
    return m.group(1).title().replace("Series", "Series") if m else "Undisclosed"


def company_from_title(title):
    m = re.match(r"^(.*?)\s+(?:has\s+)?(?:raises|raised|bags|secures|lands|nets|picks up|closes)\b", title, re.I)
    if not m:
        return None
    name = m.group(1)
    # "AI data startup Eon" -> "Eon"; "Gaurav Munjal's New Consumer AI Startup Magic" -> "Magic"
    name = re.split(r"\b(?:startup|start-up|company|maker|platform|firm|unicorn)\b", name, flags=re.I)[-1]
    name = re.sub(r"^.*[’']s\s+", "", name).strip(" -–:,")
    return name if 1 < len(name) < 40 else None


def weekly_table(items):
    """Inc42's weekly roundup carries a full table of deals."""
    deals = []
    for it in items:
        if not re.search(r"raised .* this week", it.findtext("title") or "", re.I):
            continue
        body = it.findtext("content:encoded", namespaces=NS) or ""
        link = (it.findtext("link") or "").strip()
        for row in re.findall(r"<tr>(.*?)</tr>", body, re.S):
            cells = [clean(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
            if len(cells) < 9 or cells[0] == "Date":
                continue
            date, name, sector, sub, _, size, rnd, _, lead = cells[:9]
            amt = amount(size.replace("*", ""))
            if not amt:
                m = re.search(r"(\d[\d.]*)\s?K", size)
                amt = round(float(m.group(1)) / 1000, 2) if m else None
            if not amt:
                continue
            try:
                t = dt.datetime.strptime(date, "%d %b %Y").replace(tzinfo=dt.timezone.utc)
            except ValueError:
                t = when(it)
            deals.append(dict(name=name, what=sub or sector, amt=amt, round=rnd if rnd not in ("–", "-", "") else "Undisclosed",
                              lead=lead.rstrip(".") if lead not in ("–", "-", "") else "Undisclosed", url=link, t=t.isoformat()))
    return deals


def headline_deals(items, skip_funds=True, window=DAYS):
    deals = []
    for it in items:
        title = clean(it.findtext("title"))
        desc = clean(it.findtext("description"))
        link = (it.findtext("link") or "").strip()
        t = when(it)
        if (NOW - t).days >= window or not link.startswith("https://"):
            continue
        if skip_funds and re.search(r"\bfunds?\b(?! round)|for (late-stage |early-stage )?startups|files to raise|profit|loss|revenue|\bIPO\b", title, re.I):
            continue
        name, amt = company_from_title(title), amount(title)
        if not name or not amt:
            continue
        m = re.search(r"\bto ((?:build|make|bring|help|let|take|use|grow|expand|scale|develop|remake|power|turn|fix|launch)\b.*)$", title, re.I)
        what = clean(m.group(1)[0].upper() + m.group(1)[1:], 70) if m else (clean(desc, 70) if desc else "")
        deals.append(dict(name=name, what=what or "Startup", amt=amt, round=round_of(title + " " + desc),
                          lead=lead_of(desc), url=link, t=t.isoformat()))
    return deals


def money(prev):
    out = {}
    india_items = [i for u in INDIA_FEEDS for i in fetch(u)]
    global_items = [i for u in GLOBAL_FEEDS for i in fetch(u)]
    glob = headline_deals(global_items)
    if len(glob) < 6:  # quiet week: look back a little further
        glob = headline_deals(global_items, window=14)
    found = {"india": weekly_table(india_items) + headline_deals(india_items),
             "global": glob}
    for mk, deals in found.items():
        old = prev.get("deals_raw", {}).get(mk, [])
        merged, seen = [], set()
        for d in deals + old:  # newest feed data wins
            k = re.sub(r"\W+", "", d["name"].lower())
            if k in seen or (NOW - dt.datetime.fromisoformat(d["t"])).days >= 14:
                continue
            seen.add(k)
            merged.append(d)
        merged.sort(key=lambda d: d["amt"], reverse=True)
        out[mk] = merged[:PER_MARKET]
    return out


# ---------- NBA scores + box scores (ESPN's free public JSON) ----------
ESPN = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/"
BOX_COLS = ["MIN", "PTS", "REB", "AST", "FG", "3PT", "FT", "STL", "BLK", "TO", "+/-"]


def get_json(url):
    try:
        return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
    except Exception as e:
        print("nba fetch failed:", url, e, file=sys.stderr)
        return None


def box_of(event_id):
    d = get_json(ESPN + "summary?event=" + event_id)
    out = []
    for t in (d or {}).get("boxscore", {}).get("players", []):
        st = (t.get("statistics") or [{}])[0]
        labels = st.get("labels") or []
        idx = [labels.index(c) if c in labels else None for c in BOX_COLS]
        pick = lambda row: [row[i] if i is not None and i < len(row) else "" for i in idx]
        rows = []
        for a in st.get("athletes", []):
            if a.get("didNotPlay") or not a.get("stats"):
                continue
            rows.append([a["athlete"].get("shortName") or a["athlete"].get("displayName", ""), 1 if a.get("starter") else 0] + pick(a["stats"]))
        out.append({"ab": t["team"].get("abbreviation", ""), "rows": rows, "tot": pick(st.get("totals") or [])})
    return out


def nba_games():
    et = NOW - dt.timedelta(hours=5)  # US Eastern, near enough for picking the date
    days = []
    for back in (0, 1, 2):
        day = (et - dt.timedelta(days=back)).date()
        d = get_json(ESPN + "scoreboard?dates=" + day.strftime("%Y%m%d"))
        if d is None:
            continue
        games = []
        for e in d.get("events", []):
            c = e["competitions"][0]
            stype = e["status"]["type"]
            teams = []
            for side in sorted(c["competitors"], key=lambda x: x.get("homeAway") != "away"):  # away first
                tm = side["team"]
                rec = next((r.get("summary") for r in side.get("records", []) if r.get("type") == "total"), "")
                teams.append({"ab": tm.get("abbreviation", ""), "name": tm.get("shortDisplayName", ""),
                              "color": "#" + (tm.get("color") or "888888"), "score": side.get("score", ""),
                              "win": bool(side.get("winner")), "rec": rec or ""})
            top = None
            for side in c["competitors"]:
                for l in side.get("leaders", []):
                    if l.get("name") == "points" and l.get("leaders"):
                        v = l["leaders"][0]
                        pts = int(float(v.get("value", 0)))
                        if not top or pts > top["pts"]:
                            top = {"name": v["athlete"].get("shortName", ""), "pts": pts, "ab": side["team"].get("abbreviation", "")}
            g = {"id": e["id"], "t": e["date"], "state": stype.get("state", ""), "status": stype.get("shortDetail", ""),
                 "teams": teams, "top": top}
            if stype.get("state") != "pre":
                g["box"] = box_of(e["id"])
            games.append(g)
        if games:
            days.append({"date": day.isoformat(), "games": games})
        if len(days) == 2:
            break
    return days


# ---------- cricket scores + scorecards (ESPN's free public JSON) ----------
CRK = "https://site.api.espn.com/apis/"
FRANCHISE = r"Indian Premier League|Big Bash|WBBL|International League T20|SA20|Pakistan Super League|The Hundred|Caribbean Premier|Major League Cricket|Women's Premier League"


def crk_rank(league, e):
    names = [c.get("displayName") or c.get("name") or "" for c in e.get("competitors", [])]
    intl = (e.get("class") or {}).get("internationalClassId", "0") not in ("0", "", None)
    if any(n.startswith("India") for n in names):  # India first, A sides and youth teams too
        return 0
    if intl:
        return 1
    if re.search(FRANCHISE, league.get("name", ""), re.I):
        return 2
    return None  # skip minor domestic games


def crk_stats(l):
    return {s["name"]: s.get("displayValue", "") for c in (l.get("statistics") or {}).get("categories", []) for s in c.get("stats", [])}


def scorecard(league_id, event_id):
    d = get_json(f"{CRK}site/v2/sports/cricket/{league_id}/summary?event={event_id}")
    if not d:
        return [], None
    comp = d.get("header", {}).get("competitions", [{}])[0]
    ab_of = {str(c["team"]["id"]): c["team"].get("abbreviation", "") for c in comp.get("competitors", [])}
    tot = {}
    for c in comp.get("competitors", []):
        for x in c.get("linescores", []):
            if x.get("isBatting") or x.get("runs") or x.get("wickets"):
                if x.get("overs") or x.get("runs"):
                    w = x.get("wickets", 0)
                    tot[x["period"]] = (c["team"].get("abbreviation", ""),
                                        f'{x.get("runs", 0)}{"" if w == 10 else "/" + str(w)} ({x.get("overs", 0):g} ov)')
    inns = {}
    for r in d.get("rosters", []):
        ab = r["team"].get("abbreviation", "")
        for pl in r.get("roster", []):
            name = pl["athlete"].get("battingName") or pl["athlete"].get("displayName", "")
            for ls in pl.get("linescores", []):
                per = ls.get("period")
                for l in ls.get("linescores", []):
                    st = crk_stats(l)
                    i = inns.setdefault(per, {"bat_ab": None, "bat": [], "bowl": []})
                    if st.get("batted") == "1":
                        i["bat_ab"] = ab
                        how = st.get("dismissalCard") or ("out" if st.get("outs") == "1" else "not out")
                        i["bat"].append([int(st.get("battingPosition") or 99), name, how, st.get("runs", ""), st.get("ballsFaced", ""),
                                         st.get("fours", ""), st.get("sixes", ""), st.get("strikeRate", "")])
                    elif st.get("bowled") == "1":
                        i["bowl"].append([int(st.get("bowlingPosition") or 99), name, st.get("overs", ""), st.get("maidens", ""),
                                          st.get("conceded", ""), st.get("wickets", ""), st.get("economyRate", "")])
    out, top = [], None
    for per in sorted(inns):
        i = inns[per]
        if not i["bat"]:
            continue
        bat = [b[1:] for b in sorted(i["bat"])]
        for b in bat:
            runs = int(b[2]) if str(b[2]).isdigit() else 0
            if not top or runs > top["runs"]:
                top = {"name": b[0], "runs": runs, "balls": b[3], "ab": i["bat_ab"], "no": b[1] == "not out"}
        ab, t = tot.get(per, (i["bat_ab"], ""))
        out.append({"ab": i["bat_ab"] or ab, "tot": t, "bat": bat, "bowl": [b[1:] for b in sorted(i["bowl"])]})
    return out, top


def cricket_games():
    d = get_json(CRK + "personalized/v2/scoreboard/header?sport=cricket")
    if not d:
        return []
    picks = []
    for lg in (d.get("sports") or [{}])[0].get("leagues", []):
        for e in lg.get("events", []):
            rank = crk_rank(lg, e)
            st = e.get("status")
            if rank is None or st not in ("pre", "in", "post"):
                continue
            try:
                start = dt.datetime.fromisoformat(e["date"].replace("Z", "+00:00"))
                end = dt.datetime.fromisoformat((e.get("endDate") or e["date"]).replace("Z", "+00:00"))
            except Exception:
                continue
            if st == "pre" and (rank > 1 or (start - NOW).total_seconds() > 36 * 3600):
                continue
            if st == "post" and (NOW - min(end, start + dt.timedelta(days=1))).total_seconds() > 48 * 3600:
                continue
            picks.append((rank, {"pre": 2, "in": 0, "post": 1}[st], -start.timestamp(), lg, e))
    picks.sort(key=lambda x: x[:3])
    games = []
    for rank, _, _, lg, e in picks[:8]:
        fs = (e.get("fullStatus") or {})
        teams = [{"ab": c.get("abbreviation", ""), "name": c.get("displayName", ""), "score": c.get("score", ""),
                  "win": str(c.get("winner")).lower() == "true"} for c in sorted(e.get("competitors", []), key=lambda c: c.get("order", 0))]
        status = e.get("summary") or fs.get("type", {}).get("detail", "")
        if e["status"] == "post" and fs.get("summary"):
            status = fs["summary"]
        g = {"id": e["id"], "t": e["date"], "state": e["status"], "status": status, "note": fs.get("summary", "") if e["status"] == "in" else "",
             "lg": lg.get("shortName") or lg.get("abbreviation") or lg.get("name", ""), "fmt": (e.get("class") or {}).get("eventType", ""),
             "title": e.get("title", ""), "teams": teams, "top": None, "inns": []}
        if e["status"] != "pre":
            g["inns"], g["top"] = scorecard(lg["id"], e["id"])
        games.append(g)
    return games


# ---------- F1 standings, next race, last podium (ESPN) ----------
GP_PLACES = ("Abu Dhabi|Qatar|Las Vegas|São Paulo|Sao Paulo|Mexico City|United States|Singapore|Azerbaijan|Italian|Dutch|Hungarian|"
             "Belgian|British|Austrian|Spanish|Barcelona-Catalunya|Barcelona|Madrid|Canadian|Monaco|Emilia Romagna|Miami|Saudi Arabian|Japanese|"
             "Chinese|Bahrain|Australian|Brazilian|Mexican|Portuguese|French|German|Russian|Turkish|Korean|Indian|Malaysian|Vietnamese")


def gp_name(label):
    m = re.search(r"(?:%s) Grand Prix" % GP_PLACES, label or "")
    return m.group(0) if m else (label or "")


def f1_data():
    st = get_json(CRK + "v2/sports/racing/f1/standings")
    sb = get_json(CRK + "site/v2/sports/racing/f1/scoreboard")
    if not st or not sb:
        return None
    stat = lambda e, n: next((x.get("displayValue", "") for x in e.get("stats", []) if x.get("name") == n), "")
    drivers, teams = [], []
    for ch in st.get("children", []):
        for e in ch.get("standings", {}).get("entries", []):
            if "athlete" in e:
                a = e["athlete"]
                drivers.append([int(stat(e, "rank") or 99), a.get("displayName", ""), a.get("abbreviation", ""),
                                (a.get("flag") or {}).get("alt", ""), stat(e, "championshipPts")])
            elif "team" in e:
                t = e["team"]
                teams.append([int(stat(e, "rank") or 99), t.get("displayName", ""), "#" + (t.get("color") or "888888"), stat(e, "points")])
    drivers.sort(); teams.sort()
    lg = sb["leagues"][0]
    cal = lg.get("calendar", [])

    def race_of(day_iso):
        d = get_json(CRK + "site/v2/sports/racing/f1/scoreboard?dates=" + day_iso[:10].replace("-", ""))
        for e in (d or {}).get("events", []):
            for c in e.get("competitions", []):
                if (c.get("type") or {}).get("abbreviation") == "Race":
                    return e, c
        return None, None

    def ts(x):
        return dt.datetime.fromisoformat(x.replace("Z", "+00:00"))

    nxt = last = None
    for i, c in enumerate(cal):
        if ts(c["endDate"]) < NOW - dt.timedelta(days=30):
            continue  # long finished, no need to look it up
        e, r = race_of(c["endDate"])
        if not r:
            continue
        done = (r.get("status") or {}).get("type", {}).get("completed") or r["status"]["type"].get("state") == "post"
        if done and ts(c["endDate"]) <= NOW + dt.timedelta(days=1):
            last = (c, e, r)
        elif not done and nxt is None and ts(c["endDate"]) >= NOW - dt.timedelta(days=1):
            circ = e.get("circuit") or {}
            nxt = {"name": gp_name(c.get("label", "")), "circuit": circ.get("fullName", ""),
                   "place": ", ".join(x for x in [(circ.get("address") or {}).get("city"), (circ.get("address") or {}).get("country")] if x),
                   "race": r.get("date", ""), "round": i + 1, "of": len(cal),
                   "sessions": [[(x.get("type") or {}).get("abbreviation", ""), x.get("date", ""), (x.get("status") or {}).get("type", {}).get("state", "")]
                                for x in e.get("competitions", [])]}
            break
        if ts(c["startDate"]) > NOW + dt.timedelta(days=10):
            break
    pod = None
    if last:
        c, e, r = last
        abbr = {d[1]: d[2] for d in drivers}
        top = sorted([x for x in r.get("competitors", []) if x.get("order")], key=lambda x: x["order"])[:3]
        pod = {"name": gp_name(c.get("label", "")), "date": r.get("date", ""),
               "podium": [[x["athlete"].get("displayName", ""), abbr.get(x["athlete"].get("displayName", ""), "")] for x in top]}
    return {"season": (lg.get("season") or {}).get("year", ""), "drivers": drivers, "teams": teams, "next": nxt, "last": pod}


# ---------- headlines for the News page ----------
NEWS_FEEDS = {
    "india": [("The Hindu", "https://www.thehindu.com/news/national/feeder/default.rss"),
              ("Indian Express", "https://indianexpress.com/section/political-pulse/feed/"),
              ("BBC", "https://feeds.bbci.co.uk/news/world/asia/india/rss.xml")],
    "world": [("BBC", "https://feeds.bbci.co.uk/news/world/rss.xml"),
              ("The Guardian", "https://www.theguardian.com/world/rss")],
}
SKIP_NEWS = r"\b(watch|video|quiz|in pictures|live:|live updates|horoscope|podcast|cricket|football|ipl|recipe|weather)\b"


def headlines(window=2):
    out = {}
    for mk, feeds in NEWS_FEEDS.items():
        seen, items = set(), []
        for src, url in feeds:
            for it in fetch(url):
                title = clean(it.findtext("title"))
                link = (it.findtext("link") or "").strip()
                t = when(it)
                key = re.sub(r"\W+", "", title.lower())[:50]
                if not title or not link.startswith("https://") or key in seen or (NOW - t).days >= window:
                    continue
                if re.search(SKIP_NEWS, title, re.I):
                    continue
                seen.add(key)
                items.append([title, src, link, t.isoformat()])
        items.sort(key=lambda x: x[3], reverse=True)
        out[mk] = items[:12]
    if window < 5 and any(len(v) < 6 for v in out.values()):  # quiet news day: look back a little further
        wider = headlines(5)
        out = {k: (v if len(v) >= 6 else wider[k]) for k, v in out.items()}
    return out


def main():
    prev = {}
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT, encoding="utf-8"))
        except Exception:
            prev = {}
    sp = sports()
    # keep yesterday's sport list if a feed was down today
    for k, v in sp.items():
        if len(v) < 4 and prev.get("sports", {}).get(k):
            sp[k] = prev["sports"][k]
    raw = money(prev)
    games = nba_games()
    cgames = cricket_games()
    f1 = f1_data() or prev.get("f1")
    heads = headlines()
    for k in ("india", "world"):
        if len(heads.get(k, [])) < 4 and prev.get("headlines", {}).get(k):
            heads[k] = prev["headlines"][k]
    if not cgames and prev.get("cricket_games"):
        cgames = prev["cricket_games"]
    if not games and prev.get("nba_games"):
        games = prev["nba_games"]  # ESPN down: keep the last good scores
    data = {
        "updated": f"{NOW.day} {NOW.strftime('%b %Y')}",
        "updated_iso": NOW.isoformat(),
        "sports": sp,
        "deals": {mk: [[d["name"], d["what"], d["amt"], d["round"], d["lead"], d["url"]] for d in v] for mk, v in raw.items()},
        "deals_raw": raw,
        "nba_games": games,
        "cricket_games": cgames,
        "f1": f1,
        "headlines": heads,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("nba games:", [len(d["games"]) for d in games], "cricket games:", len(cgames), "f1:", bool(f1), "headlines:", {k: len(v) for k, v in heads.items()}, "sports:", {k: len(v) for k, v in sp.items()}, "deals:", {k: len(v) for k, v in raw.items()})


if __name__ == "__main__":
    main()
