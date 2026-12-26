#!/usr/bin/env python3
"""MCP server (stdio) for the open road safety data of Belgium, the Netherlands and Germany.

Python 3.8 or later, standard library only. Reads road_data.sqlite, made by build_db.py, and never writes to it.

    python3 server.py [--db FILE]                          # MCP server on standard input and output
    python3 server.py [--db FILE] --cli TOOL '{"json":1}'  # one call from the command line
"""
import json, math, os, re, sqlite3, subprocess, sys, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("ROAD_DATA_DB") or os.path.join(HERE, "road_data.sqlite")
PLACED = ("Only records with coordinates are in a circle: 11% of the Belgian crashes have none. 18% of the Dutch crashes are placed only on a street or in a municipality "
          "and 27% on the middle of a road segment, and 1,315 Belgian crashes of 2022 and 2025 on one point for their whole municipality (field location_level).")
MAX_ROWS, SECONDS, MAX_BYTES = 200, 25, 1000000
RULES = ["A link between a crash and a bridge, a road or a work is a relation in space, not a cause.",
         "Empty values mean that the source gives none.",
         "Condition marks and numbers of bridges are not comparable between countries.",
         "Traffic on links is modelled and holds one direction; its heavy traffic is two to four times the counts on main roads. Counts are in counts, each with quantity, period and method.",
         "In works, the closure narrowed lanes means that no lane was closed."]
def fold(s):
    """Text without accents and in lower case, with a plain apostrophe, so that Liege finds Liège."""
    if s is None: return None
    s = unicodedata.normalize("NFD", str(s)).replace("\u2019", "'")
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


_con = None


def con():
    global _con
    if _con is None:
        if not os.path.isfile(DB) or os.path.getsize(DB) == 0:
            raise ValueError("data file not found: %s. Build it with build_db.py." % DB)
        _con = sqlite3.connect("file:%s?mode=ro" % DB.replace("%", "%25").replace("?", "%3f").replace("#", "%23"), uri=True, check_same_thread=False)
        _con.create_function("has_road", 2, has_road); _con.create_function("dist_m", 4, dist); _con.create_function("fold", 1, fold); _con.execute("PRAGMA query_only=ON"); _con.execute("PRAGMA cache_size=-200000")
    return _con


def rows(sql, args=(), limit=None):
    """Rows as dicts without empty fields and without the grid columns; stops after SECONDS."""
    c, end = con(), time.time() + SECONDS
    c.set_progress_handler(lambda: time.time() > end, 20000)
    try:
        cur = c.execute(sql, args)
        got = cur.fetchmany(limit) if limit else cur.fetchall()
    except sqlite3.OperationalError as e:
        raise ValueError("stopped after %d s: narrow the request (region, radius, year)" % SECONDS if "interrupt" in str(e) else str(e))
    finally:
        c.set_progress_handler(None, 0)
    names = []
    for d in cur.description:  # two columns with one name: the second gets _2
        n, i = d[0], 2
        while n in names: n = "%s_%d" % (d[0], i); i += 1
        names.append(n)
    return [{k: v for k, v in zip(names, r) if v is not None and v != "" and k not in ("gx", "gy")} for r in got]


def one(sql, args=()):
    r = rows(sql, args, 1)
    return r[0] if r else {}


def tables():
    return {r["name"]: r for r in rows("SELECT * FROM _tables")}


def cols(t):
    if t not in tables():
        raise ValueError("unknown table: %s. Tables: %s" % (t, ", ".join(sorted(tables()))))
    return [r[1] for r in con().execute('PRAGMA table_info("%s")' % t)]


def num(a, k, lo=None, hi=None, default=None):
    v = a.get(k, default)
    if v is None: return None
    try: v = float(v)
    except (TypeError, ValueError): raise ValueError("%s must be a number" % k)
    if v != v or lo is not None and v < lo or hi is not None and v > hi: raise ValueError("%s must be between %s and %s" % (k, lo, hi))
    return v


def how_many(a, default=20):
    return int(num(a, "limit", 1, MAX_ROWS, default))


def road(v):
    """N80 -> N80 and N0800, A13 -> A13 and A0130 (the register of Flanders has five characters)."""
    v = re.sub(r"[\s.-]", "", str(v)).upper()
    m = re.fullmatch(r"([ABNRT])(\d{1,3})", v)
    return [v] + (["%s%03d0" % (m.group(1), int(m.group(2)))] if m else [])


def has_road(text, codes):
    """1 when a text such as 'A 60', 'B 3 (Ast)' or 'A0130; N0800' names one of the roads in codes."""
    found = {x + y for x, y in re.findall(r"\b([A-Z]{1,2})[ .-]?(\d{1,4})\b", (text or "").upper())}
    return int(any(c in found for c in codes.split(",")))


def region(word):
    """NUTS code for a code or a name. A name that fits several regions is an error that lists them."""
    w = str(word).strip()
    if re.fullmatch(r"[A-Za-z]{2}[0-9A-Za-z]{0,3}", w) and rows("SELECT 1 FROM regions WHERE nuts3 LIKE ? LIMIT 1", (w.upper() + "%",)):
        return w.upper()
    plain = lambda x: re.sub(r"^(Prov\.|Arr\.)\s*|\s*\(\w+\)$|,.*$", "", x).strip().lower()
    al = rows("SELECT code, name, country, search_words FROM region_groups UNION ALL SELECT nuts3, region, country, NULL FROM regions")
    exact = [r for r in al if w.lower() in [r["name"].lower(), plain(r["name"])] + [x.strip().lower() for x in re.split(r"[;/]", r.get("search_words", "") + ";" + r["name"])]]
    hit = {r["code"]: r for r in exact or [r for r in al if w and w.lower() in (r["name"] + ";" + r.get("search_words", "")).lower()]}
    code = max(hit, key=len) if hit else ""
    if code and all(code.startswith(c) and len(rows("SELECT 1 FROM regions WHERE nuts3 LIKE ?", (c + "%",))) == 1 for c in hit if c != code): return code  # one place, on several levels
    if hit:
        raise ValueError("'%s' fits several regions, give the code: %s" % (w, "; ".join("%s %s (%s)" % (r["code"], r["name"], r["country"]) for r in list(hit.values())[:25])))
    raise ValueError("no region with the name '%s'. For a municipality use near, or municipality in find_bridges." % w)


def dist(lon1, lat1, lon2, lat2):
    p, q = math.radians(lat1), math.radians(lat2)
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(min(1, math.sqrt(h)))


def circle(t, lon, lat, m, where="", args=()):
    """Records of table t within m metres, nearest first, with distance_m."""
    dy = m / 111000.0; dx = dy / max(0.2, math.cos(math.radians(lat)))
    gx = range(math.floor((lon - dx) * 100), math.floor((lon + dx) * 100) + 1); gy = (math.floor((lat - dy) * 100), math.floor((lat + dy) * 100))
    out = []
    for r in rows('SELECT * FROM "%s" WHERE gx IN (%s) AND gy BETWEEN ? AND ? AND lon BETWEEN ? AND ? AND lat BETWEEN ? AND ? %s' % (t, ",".join(map(str, gx)), where),
                  (*gy, lon - dx, lon + dx, lat - dy, lat + dy, *args)):
        d = dist(lon, lat, r["lon"], r["lat"])
        if d <= m: r["distance_m"] = round(d, 1); out.append(r)
    return sorted(out, key=lambda r: r["distance_m"])


def point(a, biggest=20000, default=500):
    lon, lat = num(a, "lon", -10, 30), num(a, "lat", 35, 72)
    if lon is None or lat is None: raise ValueError("lon and lat are needed (WGS 84, decimal degrees)")
    return lon, lat, num(a, "radius_m", 1, biggest, default)


def area(a, alias=""):
    """SQL condition for the arguments country and region."""
    w, v = [], []
    if a.get("country"):
        c = str(a["country"]).upper()
        if c not in ("BE", "NL", "DE"): raise ValueError("country is BE, NL or DE")
        w.append(alias + "country=?"); v.append(c)
    if a.get("region"):
        code = region(a["region"])
        if len(code) == 5: w.append(alias + "nuts3=?"); v.append(code)
        elif len(code) == 2: w.append(alias + "country=?"); v.append(code)
        else: w.append(alias + "nuts3>=? AND " + alias + "nuts3<?"); v += [code, code + "~"]
    return w, v


def tally(rs, *keys):
    out = {}
    for k in keys:
        c = {}
        for r in rs: c[str(r.get(k, "not given"))] = c.get(str(r.get(k, "not given")), 0) + 1
        out[k] = dict(sorted(c.items(), key=lambda x: -x[1]))
    return out


def holders(ids):
    return rows("SELECT source_id, holder, licence, address FROM sources WHERE source_id IN (%s) ORDER BY source_id" % ",".join("?" * len(ids)), tuple(sorted(ids))) if ids else []


def table_sources(table, countries):
    """Sources of a table that has no source field, or of a total, for these countries."""
    out = []
    for c in sorted(countries):
        out += [r for r in rows("SELECT source_id, holder, licence, address FROM sources WHERE (in_release='yes' OR in_release LIKE 'yes%' OR ?) AND country LIKE ? AND ' '||replace(replace(tables,';',' '),',',' ')||' ' LIKE ?",
                                (LOCAL(), "%" + c + "%", "% " + table + " %")) if r not in out]
    return out


def LOCAL():
    return 1 if one("SELECT value FROM _about WHERE key='note'").get("value") else 0


def credit(rs, table=None):
    """Holders and licences of the sources behind the records."""
    ids = {s.strip() for r in rs for k in ("source_id", "sources") for s in re.split(r"[;,|]", str(r.get(k, ""))) if s.strip()}
    got = holders(ids)
    return got + [r for r in table_sources(table, {r["country"] for r in rs if r.get("country") and "source_id" not in r}) if r not in got] if table else got


def found(t, w, v, field="source_id"):
    """Number of records for a condition, and the sources behind all of them."""
    c = " AND ".join(w)
    return one('SELECT count(*) AS n FROM "%s" WHERE %s' % (t, c), v)["n"], credit(rows('SELECT DISTINCT "%s" FROM "%s" WHERE %s' % (field, t, c), v))


def join(lists):
    out = []
    for x in lists: out += [r for r in x if r not in out]
    return out


def t_about(a):
    ab = {r["key"]: r.get("value") for r in rows("SELECT * FROM _about")}
    return {**{k: v for k, v in ab.items() if v}, "maintainer": "Saba Azadegan, independent researcher", "tables": [{"name": r["name"], "rows": r["rows"], "countries": r["countries"]} for r in tables().values()],
            "rules": RULES, "cite": "Azadegan, S. (2026). %s, version %s. Zenodo. https://doi.org/10.5281/zenodo.25568485" % (ab.get("title"), ab.get("version"))}


def t_describe_table(a):
    t = str(a.get("table") or ""); have = cols(t)
    mean = {"country": "BE, NL or DE"}
    mean.update({r["field"]: r.get("meaning") for r in rows("SELECT * FROM _fields WHERE name=?", (t,))})
    e = one('SELECT * FROM "%s" LIMIT 1' % t)
    return {"table": t, "rows": tables()[t]["rows"], "countries": tables()[t]["countries"], "about": re.sub(r" Rows: .*", "", one("SELECT description FROM _sections WHERE name=?", (t,)).get("description", "")),
            "fields": [{k: v for k, v in (("name", c), ("meaning", mean.get(c)), ("example", e.get(c))) if v is not None} for c in have if c not in ("gx", "gy")]}


def t_find_bridges(a):
    w, v = area(a)
    for k in ("name", "municipality", "owner", "structure_group"):
        if a.get(k): w.append("fold(%s) LIKE ?" % ("coalesce(owner,'')||' '||coalesce(file_office,'')" if k == "owner" else k)); v.append("%" + fold(a[k]) + "%")
    if a.get("road"): w.append("has_road(coalesce(road_numbers,'')||'; '||coalesce(carries,'')||'; '||coalesce(crosses,''), ?)=1"); v.append(",".join(road(a["road"])))
    if a.get("restricted"): w.append("(restriction IS NOT NULL OR mass_limit_sign_t IS NOT NULL OR height_limit_sign_m IS NOT NULL)")
    for k, op in (("built_before", "<"), ("built_from", ">=")):
        if a.get(k) is not None: w.append("year_built %s ?" % op); v.append(num(a, k))
    if a.get("lon") is not None:
        lon, lat, m = point(a, default=1000); got = circle("bridge_clusters", lon, lat, m, "".join(" AND " + x for x in w), v); n, src = len(got), credit(got)
    else:
        if not w: raise ValueError("give at least one condition: region, country, name, municipality, road, owner, or lon and lat")
        c = " AND ".join(w); n, src = found("bridge_clusters", w, v, "sources")
        got = rows("SELECT * FROM bridge_clusters WHERE %s ORDER BY n_records DESC, cluster_id LIMIT %d" % (c, how_many(a)), v)
    show = ("cluster_id", "structure_group", "name", "municipality", "nuts3", "carries", "crosses", "road_numbers", "owner", "file_office", "year_built", "length_m", "service_state", "restriction", "last_inspection", "mass_limit_sign_t", "height_limit_sign_m",
            "condition_value", "condition_scale", "condition_class_2020", "condition_class_2026", "condition_known", "crashes_injury_on_bridge_links", "crash_years", "works_on_structure", "road_count_road", "road_count_vehicles_per_day", "road_count_directions", "road_count_year", "road_count_m", "nearest_count_vehicles_per_day", "nearest_count_directions", "nearest_count_year", "nearest_count_m", "distance_m", "lon", "lat")
    got = got[:how_many(a)]
    return {"found": n, "shown": len(got), "bridges": [{k: r[k] for k in show if k in r} for r in got], "sources": src,
            **({"note": "Road numbers of bridges are recorded for Flanders and Germany. The Dutch and Walloon files give few or none."} if a.get("road") else {})}


def t_get_bridge(a):
    cid = str(a.get("cluster_id") or "").upper(); b = one("SELECT * FROM bridge_clusters WHERE cluster_id=?", (cid,))
    if not b and one("SELECT name FROM sqlite_master WHERE name=?", ("bridge_codes",)):
        o = one("SELECT * FROM bridge_codes WHERE old_code=?", (cid,))
        if o and o.get("new_code"): raise ValueError("the code %s of version 1.4.0 is no longer used. The bridge is now %s." % (cid, o["new_code"]))
    if not b: raise ValueError("no bridge with cluster_id %s. Use find_bridges first." % cid)
    key = {"bridges": "bridge_id", "works": "work_id", "crashes": "crash_id", "count_sites": "site_id", "links": "link_id", "limit_signs": "sign_id", "pavement_surface": "surface_id", "detours": "detour_id",
           "dangerous_points": "point_id", "safety_measures": "measure_id"}
    m, out, src = rows('SELECT * FROM bridge_members WHERE cluster_id=?', (cid,)), {}, [credit([b])]
    for t in sorted({r["table"] for r in m}):
        ids = {r["record_id"]: r for r in m if r["table"] == t}
        full = []
        for i in range(0, len(ids), 500):
            part = list(ids)[i:i + 500]; full += rows('SELECT * FROM "%s" WHERE "%s" IN (%s) AND country=?' % (t, key[t], ",".join("?" * len(part))), part + [b["country"]])
        for r in full: r.update({k: ids[str(r[key[t]])][k] for k in ("relation", "distance_m") if k in ids[str(r[key[t]])]})
        full.sort(key=lambda r: (r.get("distance_m", 0), str(r.get("start", "")))); src.append(credit(full, t))
        out[t] = {"records": len(full), **({"by_severity": tally(full, "severity")["severity"], "by_year": dict(sorted(tally(full, "year")["year"].items()))} if t == "crashes" else {}), "list": full[:how_many(a, 10)]}
    if "bridge_condition" in tables():
        r = rows("SELECT * FROM bridge_condition WHERE cluster_id=?", (cid,))
        if r: out["bridge_condition"] = {"records": len(r), "list": r}; src.append(credit(r))
    return {"bridge": b, "linked_records": out, "sources": join(src), "rules": RULES}


def t_near(a):
    lon, lat, m = point(a); want = a.get("tables") or ["bridge_clusters", "works", "crashes", "count_sites", "limit_signs", "dangerous_points", "detours", "pavement_surface", "links", "road_segments", "structures", "road_features", "street_counts"]; want = [t for t in want if a.get("tables") or t in tables()]
    if isinstance(want, str): want = [x.strip() for x in want.split(",")]
    out, src = {}, []
    for t in want:
        if "gx" not in cols(t): raise ValueError("table %s has no coordinates" % t)
        got = circle(t, lon, lat, m); shown = got[:how_many(a, 5)]; src.append(credit(got, t))
        out[t] = {"found": len(got), **(tally(got, "severity", "year") if t == "crashes" else tally(got, "kind", "closure") if t == "works" else {}), "nearest": shown}
    return {"point": [lon, lat], "radius_m": m, "tables": out, "sources": join(src), "rules": RULES + ([PLACED] if "crashes" in out else [])}


def t_crash_counts(a):
    by = a.get("by") or ["severity"]; by = [by] if isinstance(by, str) else by; f = a.get("where") or {}
    ok = [c for c in cols("crashes") if c not in ("crash_id", "lon", "lat", "gx", "gy")]
    if not isinstance(f, dict): raise ValueError('where is an object: {"severity": "fatal"}')
    for k in list(by) + list(f):
        if k not in ok: raise ValueError("unknown field %s. Fields: %s" % (k, ", ".join(ok)))
    if len(by) > 3: raise ValueError("at most three fields in by")
    w, v = area(a); y0, y1 = num(a, "year_from"), num(a, "year_to")
    if not w and a.get("lon") is None: raise ValueError("give region, country, or lon and lat")
    for k, x in f.items():
        if isinstance(x, (list, dict)): raise ValueError("one value per field in where")
        w.append('"%s"%s' % (k, " IS NULL" if x is None else "=?")); v += [] if x is None else [x]
    if y0 is not None: w.append("year>=?"); v.append(y0)
    if y1 is not None: w.append("year<=?"); v.append(y1)
    if a.get("lon") is not None:
        lon, lat, m = point(a); c = {}; got = circle("crashes", lon, lat, m, "".join(" AND " + x for x in w), v)
        for r in got: k = tuple(r.get(b) for b in by); c[k] = c.get(k, 0) + 1
        t = [{**{b: x for b, x in zip(by, k) if x is not None}, "crashes": n} for k, n in sorted(c.items(), key=lambda q: str(q[0]))]; land = {r["country"] for r in got}
    else:
        g = ",".join('"%s"' % k for k in by)
        t = rows("SELECT %s, count(*) AS crashes FROM crashes WHERE %s GROUP BY %s ORDER BY %s" % (g, " AND ".join(w), g, g), v)
        land = {r["country"] for r in rows("SELECT DISTINCT country FROM crashes WHERE " + " AND ".join(w), v)}
    return {"total": sum(r["crashes"] for r in t), "table": t[:MAX_ROWS], **({"note": "table cut at %d of %d rows" % (MAX_ROWS, len(t))} if len(t) > MAX_ROWS else {}), "sources": table_sources("crashes", land), "rules": RULES[:2] +
            ["The Dutch table holds all registered crashes, also damage only, without month or day. Belgium and Germany hold crashes with injury."] + ([PLACED] if a.get("lon") is not None else [])}


def t_find_works(a):
    w, v = area(a)
    if a.get("road"): r = road(a["road"]); w.append("road IN (%s)" % ",".join("?" * len(r))); v += r
    for k in ("kind", "closure", "owner", "description"):
        if a.get(k): x = str(a[k]); e = k == "closure" and x.lower() == "lanes"; w.append('"%s"%s' % (k, "=?" if e else " LIKE ?")); v.append("lanes" if e else "%" + x + "%")
    for k, c in (("active_from", """("end">=? OR "end" IS NULL AND status='under way')"""), ("active_to", "start<=?")):
        if a.get(k):
            if not re.fullmatch(r"\d{4}(-\d\d(-\d\d)?)?", str(a[k])): raise ValueError("%s is a date: 2024-05-31" % k)
            w.append(c); v.append(str(a[k]) if k == "active_from" else str(a[k]) + "~")
    if a.get("lon") is not None:
        lon, lat, m = point(a); got = circle("works", lon, lat, m, "".join(" AND " + x for x in w), v); n, src = len(got), credit(got)
    else:
        if not w: raise ValueError("give at least one condition: region, country, road, kind, or lon and lat")
        c = " AND ".join(w); n, src = found("works", w, v)
        got = rows("SELECT * FROM works WHERE %s ORDER BY start DESC LIMIT %d" % (c, how_many(a)), v)
    got = got[:how_many(a)]
    return {"found": n, "shown": len(got), "works": got, "sources": src, "note": "The periods of one works site share site_key. The closure narrowed lanes means that no lane was closed. Works of the Netherlands are a snapshot of one day. Works under way without an end count as active; planned works without dates are not found by date."}


def t_traffic_counts(a):
    w, v = area(a)
    if a.get("road"): r = road(a["road"]); w.append("road IN (%s)" % ",".join("?" * len(r))); v += r
    if a.get("site_id"): w.append("site_id=?"); v.append(str(a["site_id"]))
    if a.get("lon") is not None: s = circle("count_sites", *point(a, default=1000), "".join(" AND " + x for x in w), v); n = len(s); s.sort(key=lambda x: str(x.get("note") or "").startswith("not in the network") or x.get("road_part") not in (None, "main carriageway")); s = s[:how_many(a, 5)]      # sections of national roads that ended, ramps, interchanges and parts of the lanes come last
    elif w: n = found("count_sites", w, v)[0]; s = rows("SELECT * FROM count_sites WHERE %s ORDER BY last_year DESC, site_id LIMIT %d" % (" AND ".join(w), how_many(a, 5)), v)
    else: raise ValueError("give site_id, road, region, or lon and lat")
    for x in s:
        x["per_year"] = rows("SELECT year, quantity, period, directions, method, count(*) AS n_values, round(avg(value)) AS mean, min(value) AS lowest, max(value) AS highest" + (", min(value_plausible) AS value_plausible" if "value_plausible" in cols("counts") else "") + " FROM counts WHERE site_id=? AND year>? "
                             "GROUP BY year, quantity, period, directions, method ORDER BY year DESC, quantity", (x["site_id"], (x.get("last_year") or 9999) - num(a, "years", 1, 40, 5)))
        if "street_counts" in tables():
            q = rows("SELECT * FROM street_counts WHERE site_id=?", (x["site_id"],))
            if q: x["street_counts"] = {k: q[0][k] for k in q[0] if k not in ("site_id", "country", "nuts3", "lon", "lat", "gx", "gy", "source_id")}
    return {"found": n, "shown": len(s), "sites": s, "sources": credit(s), "note": "mean, lowest and highest are over the values that the source gives for that year (n_values): months for Belgian monthly counts, one value for a yearly count. value_plausible is no where a loop gave a volume that the road cannot carry or that its other years contradict, and doubtful where the two directions differ too much, a month is almost empty, the length of the vehicles was not measured, or a volume stands alone against the other years of its place. Volumes of Dutch national roads are not always counted: see method, and note for sections that ended. road_part tells whether a Belgian place lies on a main carriageway, an interchange, a ramp or a part of the lanes. street_counts, at Telraam sensors, holds the mean day of 7:00 to 19:00 from April to September 2026 and the V85 of the cars in km/h; prefer it to the count of one day in per_year. The speeds are estimates of the sensor."}


def t_road_attributes(a):
    """Lengths and numbers per value, over the segments of a road, a region or a circle."""
    if not (a.get("road") or a.get("region") or a.get("lon") is not None): raise ValueError("give road, region, or lon and lat")
    w, v = area(a); have, out, src = tables(), {}, []
    if a.get("lon") is not None:
        lon, lat, m = point(a); dy = m / 111000.0; dx = dy / max(0.2, math.cos(math.radians(lat))); gx = range(math.floor((lon - dx) * 100), math.floor((lon + dx) * 100) + 1)
        w += ["gx IN (%s) AND gy BETWEEN ? AND ? AND dist_m(lon, lat, ?, ?)<=?" % ",".join(map(str, gx))]; v += [math.floor((lat - dy) * 100), math.floor((lat + dy) * 100), lon, lat, m]
    rw, rv = "", []
    if a.get("road"):
        c = road(a["road"]); q = ",".join("?" * len(c)); n = re.fullmatch(r"[AN](\d{1,3})", c[0]); rw = "(road IN (%s) OR substr(road,1,5) IN (%s)%s)"; rv = c + c
        dutch = [("%03d" % int(n.group(1)), "state road %d" % int(n.group(1)))] if n else []
    def cond(t):
        x, y = list(w), list(v)
        if a.get("road"):
            if t == "transport_routes": x.append("(road IN (%s) OR segment_id IN (SELECT segment_id FROM road_segments WHERE road IN (%s) OR substr(road,1,5) IN (%s)))" % (q, q, q)); y += c * 3
            else:
                e = " OR (country='NL' AND road=?%s)" % (" AND manager_type='state'" if t == "road_segments" else "") if dutch and t in ("road_segments", "road_features", "structures") else ""
                x.append(rw % (q, q, e)); y += rv + ([dutch[0][0 if t == "road_segments" else 1]] if e else [])
        return " AND ".join(x), y
    def group(t, field, extra=""):
        x, y = cond(t); return rows('SELECT "%s" AS value, count(*) AS n, round(sum(length_m)/1000, 1) AS km FROM "%s" WHERE %s%s GROUP BY 1 ORDER BY n DESC LIMIT 40' % (field, t, x, extra), y)
    def total(t):
        x, y = cond(t); src.append(credit(rows('SELECT DISTINCT source_id FROM "%s" WHERE %s' % (t, x), y))); return one('SELECT count(*) AS n FROM "%s" WHERE %s' % (t, x), y).get("n", 0)
    if "road_segments" in have and total("road_segments"):
        x, y = cond("road_segments"); s = one("SELECT count(*) AS segments, round(sum(length_m)/1000, 1) AS km, round(avg(width_m), 1) AS mean_width_m, min(limit_total_mass_t) AS lowest_mass_limit_t, min(limit_axle_load_t) AS lowest_axle_load_t, min(limit_height_m) AS lowest_height_m FROM road_segments WHERE " + x, y)
        out["road_segments"] = {**s, "by_speed_limit": group("road_segments", "max_speed"), "by_lanes": group("road_segments", "lanes", " AND lanes IS NOT NULL"), "by_class": group("road_segments", "road_class", " AND road_class IS NOT NULL")}
        if a.get("lon") is not None: out["road_segments"]["nearest"] = rows("SELECT *, round(dist_m(lon, lat, ?, ?), 1) AS distance_m FROM road_segments WHERE %s ORDER BY distance_m LIMIT %d" % (x, how_many(a, 5)), [lon, lat] + y)
    if "transport_routes" in have and total("transport_routes"):
        x, y = cond("transport_routes"); out["transport_routes"] = rows("SELECT network, route_status, max_mass_t, max_height_m, max_length_m, max_width_m, count(*) AS n, round(sum(length_m)/1000, 1) AS km, sum(extra_restriction IS NOT NULL) AS with_further_restriction FROM transport_routes WHERE %s GROUP BY 1, 2, 3, 4, 5, 6 ORDER BY n DESC" % x, y)
    if "cycle_paths" in have and total("cycle_paths"): out["cycle_paths"] = group("cycle_paths", "path_type")
    if "cycle_path_condition" in have and total("cycle_path_condition"): out["cycle_path_evenness_1_is_best"] = group("cycle_path_condition", "evenness_class", " AND measure='evenness'"); out["cycle_path_layout_score_1_is_best"] = group("cycle_path_condition", "layout_score", " AND measure='layout'")
    if "road_features" in have and total("road_features"): out["road_features"] = group("road_features", "kind")
    if "structures" in have and total("structures"): out["structures"] = group("structures", "structure_kind")
    return {"found": bool(out), **out, "sources": join(src), "note": "km adds the lengths of all segments, so a road with two carriageways counts twice. Speed limits: Flanders, Brussels (part) and the Netherlands. Germany has no such records in the files."}


def t_region_profile(a):
    if not a.get("region"): raise ValueError("region is needed: a name or a NUTS code")
    code = region(a["region"]); r = rows("SELECT * FROM regions WHERE nuts3 LIKE ? ORDER BY nuts3", (code + "%",))
    add = [k for k in r[0] if isinstance(r[0][k], (int, float)) and not k.startswith(("lon", "lat")) and k != "crash_first_year"]
    show = ("nuts3", "region", "area_km2", "bridge_clusters", "works", "crashes_injury", "crashes_fatal", "crash_first_year", "count_sites")
    return {"code": code, "level_3_regions": len(r), "shown": min(len(r), how_many(a, 50)), "regions": [{k: x[k] for k in show if k in x} for x in r][:how_many(a, 50)], "total": {k: round(sum(x.get(k) or 0 for x in r), 1) for k in add},
            "sources": join([table_sources(t, {x["country"] for x in r}) for t in ("bridges", "works", "crashes", "count_sites")]),
            "rules": RULES + ["crashes: all registered crashes, in the Netherlands also damage only. Use crashes_injury to compare."]}


def t_sources(a):
    w, v = [], []
    if a.get("country"): w.append("country LIKE ?"); v.append("%" + str(a["country"]).upper() + "%")
    if a.get("table"): w.append("tables LIKE ?"); v.append("%" + str(a["table"]) + "%")
    if a.get("word"): w.append("(title||' '||holder||' '||what_it_is||' '||source_id) LIKE ?"); v.append("%" + str(a["word"]) + "%")
    return {"sources": rows("SELECT * FROM sources" + (" WHERE " + " AND ".join(w) if w else ""), v)}


READ = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, getattr(sqlite3, "SQLITE_RECURSIVE", 33)}


def t_sql(a):
    """Runs in a process of its own, so that a query that does not end can be stopped."""
    q = str(a.get("query") or "").strip().rstrip(";")
    if not re.match(r"(?is)(select|with)\b", q): raise ValueError("one SELECT statement")
    if not os.environ.get("ROAD_DATA_CHILD"):
        try: p = subprocess.run([sys.executable, os.path.abspath(__file__), "--db", DB, "--cli", "sql", json.dumps({**a, "query": q})], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=SECONDS + 3, env={**os.environ, "ROAD_DATA_CHILD": "1", "PYTHONIOENCODING": "utf-8"})
        except subprocess.TimeoutExpired: raise ValueError("stopped after %d s: narrow the request" % SECONDS)
        if p.returncode: raise ValueError(re.sub(r"^error: ", "", p.stderr.decode("utf-8", "replace").strip().split("\n")[-1])[:500] or "the query failed")
        if len(p.stdout) > MAX_BYTES: raise ValueError("the answer is larger than 1 MB: ask for fewer columns or rows")
        return json.loads(p.stdout.decode("utf-8", "replace"))
    con().set_authorizer(lambda action, x, y, d, t: sqlite3.SQLITE_OK if action in READ and str(y).lower() != "load_extension" else sqlite3.SQLITE_DENY)
    got = rows(q, (), how_many(a, 50) + 1)
    return {"rows": got[:how_many(a, 50)], "more": len(got) > how_many(a, 50), "rules": RULES + ["This answer names no sources: look them up with the tool sources."]}


S = lambda d: {"type": "string", "description": d}
N = lambda d: {"type": "number", "description": d}
PLACE = {"region": S("Name or NUTS 2024 code: Flanders, BE22 (Belgian Limburg), NL42, DE"), "country": S("BE, NL or DE"), "lon": N("Longitude, WGS 84"), "lat": N("Latitude, WGS 84"), "radius_m": N("Radius around lon, lat in metres")}
LIMIT = {"limit": {"type": "integer", "description": "Most records to return, up to %d" % MAX_ROWS}}
SPEC = [
    ("about", "What the data hold: version, date, tables with rows and countries, rules for use, how to cite.", {}, []),
    ("describe_table", "Fields of one table with their meaning and an example.", {"table": S("Table name from about")}, ["table"]),
    ("find_bridges", "Bridges, tunnels and other structures by place, name, municipality, road, owner, year or restriction. One row per structure, joined from all sources.",
     {**PLACE, "name": S("Part of the name"), "municipality": S("Municipality"), "road": S("Road number on, under or beside the bridge: N80, A2"), "owner": S("Owner"), "structure_group": S("bridge, tunnel or underpass, wildlife crossing"),
      "restricted": {"type": "boolean", "description": "Only with a traffic restriction or a mass or height sign"}, "built_from": N("Year"), "built_before": N("Year"), **LIMIT}, []),
    ("get_bridge", "One bridge with every linked record: works, crashes within 100 m, counts, signs, detours, pavement, modelled traffic.", {"cluster_id": S("BR-BE-..., from find_bridges"), "limit": {"type": "integer", "description": "Records per table, default 10"}}, ["cluster_id"]),
    ("near", "Everything around a point: number and nearest records per table.", {**{k: PLACE[k] for k in ("lon", "lat", "radius_m")}, "tables": {"type": "array", "items": {"type": "string"}, "description": "Tables to search; default: the main ones"}, "limit": {"type": "integer", "description": "Records per table, default 5"}}, ["lon", "lat"]),
    ("crash_counts", "Number of crashes in a region or a circle, by up to three fields (year, severity, surface, light, weather, road_type, speed_limit, on_bridge ...).",
     {**PLACE, "by": {"type": "array", "items": {"type": "string"}, "description": "Fields to count by; default severity"}, "where": {"type": "object", "description": "Exact values of fields, e.g. {\"severity\": \"fatal\", \"on_bridge\": 1}"}, "year_from": N("First year"), "year_to": N("Last year")}, []),
    ("find_works", "Road works by place, road, kind, closure or date.", {**PLACE, "road": S("N80, A2"), "kind": S("pavement, structure, road equipment ..."), "closure": S("Part of the closure field"), "owner": S("Owner"), "description": S("Word in the description"),
     "active_from": S("Works that end on or after this date, 2024-01-01"), "active_to": S("Works that start on or before this date"), **LIMIT}, []),
    ("traffic_counts", "Counting places with their values per year.", {"site_id": S("Counting place"), "road": S("N80, A2"), **PLACE, "years": {"type": "integer", "description": "Number of latest years, default 5"}, **LIMIT}, []),
    ("road_attributes", "Speed limits, width, lanes, mass and height limits, networks for exceptional transport, cycle paths and their condition, barriers, junctions and structures of a road, a region or a circle.", {"road": S("N80, A2"), **PLACE, **LIMIT}, []),
    ("region_profile", "Totals of a region or a group of regions: structures, works, crashes, counting places.", {"region": PLACE["region"], "limit": {"type": "integer", "description": "Regions of level 3 to list, default 50"}}, ["region"]),
    ("sources", "Sources with holder, licence, period, address and tables.", {"country": S("BE, NL or DE"), "table": S("Table name"), "word": S("Word in title or holder")}, []),
    ("sql", "One read-only SELECT (SQLite) for a question that the other tools do not answer. Look at describe_table first. Stops after %d seconds." % SECONDS, {"query": S("SELECT ..."), **LIMIT}, ["query"]),
]
FUNCS = {n: globals()["t_" + n] for n, *_ in SPEC}
TOOLS = [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": p, "required": r}, "annotations": {"readOnlyHint": True, "openWorldHint": False}} for n, d, p, r in SPEC]
SUPPORTED = ("2025-06-18", "2025-03-26", "2024-11-05")


def call(name, args):
    if name not in FUNCS: raise ValueError("unknown tool: %s" % name)
    if not isinstance(args, dict): raise ValueError("arguments must be an object")
    known = next(p for n, _, p, _ in SPEC if n == name)
    args = {k: x for k, x in args.items() if x is not None}
    bad = [k for k in args if k not in known]
    if bad: raise ValueError("unknown argument %s. Arguments: %s" % (", ".join(bad), ", ".join(known) or "none"))
    out = FUNCS[name](args)
    if args.get("region") and name != "region_profile":  # say which region a name was taken for
        code = region(args["region"]); r = one("SELECT name FROM region_groups WHERE code=? UNION ALL SELECT region FROM regions WHERE nuts3=?", (code, code))
        out = {"region": {"code": code, "name": r.get("name")}, **out}
    if os.environ.get("ROAD_DATA_CHILD"): return out
    note = one("SELECT value FROM _about WHERE key='note'").get("value")
    return {**out, "copy": note} if note else out


def handle(q):
    """The answer to one message, or None for a notification."""
    if not isinstance(q, dict): return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "invalid request"}}
    mid, method, p = q.get("id"), q.get("method"), q.get("params") or {}
    if mid is None: return None
    good = lambda x: {"jsonrpc": "2.0", "id": mid, "result": x}
    if not isinstance(p, dict): return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": "params must be an object"}}
    if method == "initialize":
        v = p.get("protocolVersion")
        return good({"protocolVersion": v if v in SUPPORTED else SUPPORTED[0], "capabilities": {"tools": {}}, "serverInfo": {"name": "open-road-safety-data", "version": "1.4.0"},
                     "instructions": "Open road safety data for Belgium, the Netherlands and Germany. Start with about. " + " ".join(RULES) + " Name the holders of the sources in every answer."})
    if method == "tools/list": return good({"tools": TOOLS})
    if method == "ping": return good({})
    if method == "tools/call":
        try: return good({"content": [{"type": "text", "text": json.dumps(call(p.get("name"), p.get("arguments") or {}), ensure_ascii=False)}]})
        except Exception as e: return good({"content": [{"type": "text", "text": "error: %s" % e}], "isError": True})  # report it, keep the server alive
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found: %s" % method}}


def main():
    global DB
    argv = sys.argv[1:]
    if "--db" in argv: i = argv.index("--db"); DB = os.path.expanduser(argv[i + 1]); del argv[i:i + 2]
    if argv[:1] == ["--cli"]:
        try: print(json.dumps(call(argv[1], json.loads(argv[2]) if len(argv) > 2 else {}), ensure_ascii=False, indent=1))
        except Exception as e: sys.exit("error: %s" % e)
        return
    for line in sys.stdin.buffer:
        if not line.strip(): continue
        try: q = json.loads(line.decode("utf-8", "replace"))
        except (ValueError, RecursionError): out = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        else:
            out = [x for x in map(handle, q) if x] if isinstance(q, list) and q else handle(q)  # a list is a batch (protocol 2025-03-26)
        if out: sys.stdout.buffer.write(json.dumps(out, ensure_ascii=False).encode("utf-8", "replace") + b"\n"); sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
