#!/usr/bin/env python3
"""Checks of the server against the Parquet files, over the protocol that a client uses.

    pip install pyarrow pandas
    python3 build_db.py && python3 test_server.py [--data DIR] [--db FILE]
"""
import argparse, glob, json, os, subprocess, sys, zipfile
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("--data", default=os.path.dirname(HERE)); ap.add_argument("--db", default=os.path.join(HERE, "road_data.sqlite")); a = ap.parse_args()
p = subprocess.Popen([sys.executable, os.path.join(HERE, "server.py"), "--db", a.db], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
bad = done = 0


def ask(method, params=None, mid=1):
    p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": mid, "method": method, "params": params or {}}) + "\n"); p.stdin.flush()
    return json.loads(p.stdout.readline())


def tool(name, /, **args):
    r = ask("tools/call", {"name": name, "arguments": args})["result"]; t = r["content"][0]["text"]
    return {"error": t} if r.get("isError") else json.loads(t)


def check(what, got, want):
    global bad, done
    done += 1; ok = got == want; bad += not ok
    print("%-4s %s%s" % ("ok" if ok else "BAD", what, "" if ok else ": %r, expected %r" % (got, want)))


def table(t, c): return pd.read_parquet(os.path.join(a.data, "data", t, c + ".parquet"))
def metres(d, lon, lat):
    x1, y1, x2, y2 = map(np.radians, (d.lon.astype(float), d.lat.astype(float), lon, lat))
    return 2 * 6371008.8 * np.arcsin(np.sqrt(np.sin((y2 - y1) / 2) ** 2 + np.cos(y1) * np.cos(y2) * np.sin((x2 - x1) / 2) ** 2))


i = ask("initialize", {"protocolVersion": "2025-06-18"})["result"]
check("protocol version", i["protocolVersion"], "2025-06-18")
check("tools have schemas", all(t["inputSchema"]["type"] == "object" for t in ask("tools/list")["result"]["tools"]), True)
check("manifest lists the tools", [t["name"] for t in json.load(open(os.path.join(HERE, "manifest.json"), encoding="utf-8"))["tools"]], [t["name"] for t in ask("tools/list")["result"]["tools"]])

z = os.path.join(HERE, "open-road-safety-data.mcpb")
if os.path.exists(z): check("the bundle holds these files", {n: zipfile.ZipFile(z).read(n) for n in ("server.py", "manifest.json")}, {n: open(os.path.join(HERE, n), "rb").read() for n in ("server.py", "manifest.json")})

import pyarrow.parquet as pq
have = {t["name"]: t["rows"] for t in tool("about")["tables"]}
for t in sorted(os.listdir(os.path.join(a.data, "data"))):
    f = glob.glob(os.path.join(a.data, "data", t, "*.parquet"))
    if f: check("rows of " + t, have.get(t), sum(pq.ParquetFile(x).metadata.num_rows for x in f))

for c, code, y in (("BE", "BE22", 2023), ("NL", "NL42", 2022), ("DE", "DEA23", 2021)):
    d = table("crashes", c); d = d[d.nuts3.astype(str).str.startswith(code)]
    e = d[d.year >= y].severity.astype(str).value_counts().to_dict()
    check("crashes by severity in %s from %d" % (code, y), {r["severity"]: r["crashes"] for r in tool("crash_counts", region=code, year_from=y)["table"]}, e)
    lon, lat = float(d.lon.median()), float(d.lat.median())
    for t in ("crashes", "works", "count_sites", "links"):
        if not os.path.exists(os.path.join(a.data, "data", t, c + ".parquet")): continue
        n = int((metres(table(t, c), lon, lat) <= 1500).sum()); others = sum(int((metres(table(t, o), lon, lat) <= 1500).sum()) for o in ("BE", "NL", "DE") if o != c and os.path.exists(os.path.join(a.data, "data", t, o + ".parquet"))) if t == "count_sites" else 0
        check("%s within 1500 m of a point in %s" % (t, code), tool("near", lon=lon, lat=lat, radius_m=1500, tables=[t])["tables"][t]["found"], n + others)

m = pd.read_parquet(os.path.join(a.data, "clusters", "bridge_members_BE.parquet")); big = m.cluster_id.value_counts().index[0]
g = tool("get_bridge", cluster_id=big, limit=200)["linked_records"]
check("linked records of %s" % big, {t: g[t]["records"] for t in g}, m[m.cluster_id == big].groupby("table", observed=True).record_id.nunique().to_dict())
w = table("works", "BE"); s = w[(w.road == "N0800") & w.nuts3.astype(str).str.startswith("BE22") & w.kind.astype(str).str.contains("pavement")]
check("pavement works on N80 in BE22", tool("find_works", road="N80", region="BE22", kind="pavement")["found"], len(s))
r = tool("traffic_counts", site_id="BE-A70041", years=40)["sites"][0]["per_year"]; k = table("counts", "BE"); k = k[k.site_id == "BE-A70041"]
check("counts of one site", (sum(x["n_values"] for x in r), max(x["highest"] for x in r)), (len(k), float(k.value.max())))

n = pd.read_parquet(os.path.join(a.data, "clusters", "bridge_members_NL.parquet")); l = table("links", "NL"); b = n[(n.table == "links") & n.record_id.astype(str).isin(table("links", "DE").link_id.astype(str))].cluster_id.iloc[0]
g = tool("get_bridge", cluster_id=b, limit=200)["linked_records"]["links"]
check("links of %s are those of its own country" % b, (g["records"], {r["country"] for r in g["list"]}), (n[(n.cluster_id == b) & (n.table == "links")].record_id.nunique(), {"NL"}))
d = table("crashes", "NL"); lon, lat = 5.69, 50.85
check("crashes marked on a bridge in a circle", tool("crash_counts", lon=lon, lat=lat, radius_m=3000, where={"on_bridge": True})["total"], int(((metres(d, lon, lat) <= 3000) & (d.on_bridge == 1)).sum()))
w = table("works", "NL"); day = "2026-12-22"
check("Dutch works on one day, with those without an end", tool("find_works", country="NL", active_from=day, active_to=day)["found"], int(((w.start <= day + "~") & ((w.end >= day) | (w.end.isna() & (w.status == "under way")))).sum()))
q = table("road_segments", "BE"); q = q[q.road.astype(str).str[:5] == "N0800"]; g = tool("road_attributes", road="N80", country="BE")
check("speed limits on N80", {r["value"]: r["n"] for r in g["road_segments"]["by_speed_limit"] if "value" in r}, {int(k): v for k, v in q.max_speed.value_counts().items()})
y = table("cycle_paths", "BE"); check("cycle path sections on N80", sum(r["n"] for r in g["cycle_paths"]), int((y.road.astype(str).str[:5] == "N0800").sum()))
q = table("road_segments", "NL"); check("segments of the state road A2", tool("road_attributes", road="A2", country="NL")["road_segments"]["segments"], int(((q.road == "002") & (q.manager_type == "state")).sum()))
check("segments within 800 m of a point", tool("road_attributes", lon=5.69, lat=50.85, radius_m=800)["road_segments"]["segments"], int((metres(q, 5.69, 50.85) <= 800).sum()) + int((metres(table("road_segments", "BE"), 5.69, 50.85) <= 800).sum()))
s = tool("traffic_counts", lon=5.70, lat=50.85, radius_m=20000, region="BE22", limit=200)["sites"]
check("counting places keep to the region", {x["nuts3"][:4] for x in s}, {"BE22"})
check("sources of all works found, not only of those shown", len(tool("find_works", region="BE22", limit=1)["sources"]), table("works", "BE")[lambda x: x.nuts3.astype(str).str.startswith("BE22")].source_id.nunique())
check("an unknown argument is refused", "unknown argument year" in tool("crash_counts", region="BE22", year=2023).get("error", ""), True)
check("a name in English", tool("region_profile", region="Flanders")["code"], "BE2")
check("every field has a meaning", [(t, f["name"]) for t in have for f in tool("describe_table", table=t)["fields"] if "meaning" not in f], [])
check("sql", tool("sql", query="select 1 as a, 2 as a")["rows"], [{"a": 1, "a_2": 2}])
check("sql works again", tool("sql", query="select count(*) as n from regions")["rows"], [{"n": len(pd.read_csv(os.path.join(a.data, "data", "regions.csv")))}])
check("sql refuses an answer of more than 1 MB", "1 MB" in tool("sql", query="select printf('%.2000000c', 'x') as a").get("error", ""), True)
for what, args, word in (("a second statement", {"query": "select 1; drop table crashes"}, "one statement"), ("a write", {"query": "with a as (select 1) delete from crashes"}, "not authorized"), ("a pragma", {"query": "pragma user_version=1"}, "SELECT"),
                         ("a pragma function", {"query": "select 1 where 1=(select 1) union select * from pragma_database_list"}, "error")):
    check("sql refuses " + what, word in tool("sql", **args).get("error", ""), True)
check("a name with several regions is refused", "several regions" in tool("region_profile", region="Limburg").get("error", ""), True)
plain = lambda s: "".join(c for c in __import__("unicodedata").normalize("NFD", str(s)).replace("\u2019", "'") if not __import__("unicodedata").combining(c)).lower()
c = pd.concat([pd.read_parquet(os.path.join(a.data, "clusters", "bridges_%s.parquet" % k), columns=["name", "municipality"]) for k in ("BE", "NL", "DE")])
for k in ("municipality", "name"):
    m = plain(next(x for x in c[k].dropna().value_counts().index if plain(x) != str(x).lower()))
    check("a %s without its accents: %s" % (k, m), tool("find_bridges", **{k: m}, limit=1)["found"], int(c[k].dropna().map(lambda x: m in plain(x)).sum()))
check("unknown tool", tool("nothing").get("error"), "error: unknown tool: nothing")
check("unknown method", ask("nothing")["error"]["code"], -32601)
for what, text in (("text that is not JSON", "not json"), ("deep JSON", "[" * 100000)):
    p.stdin.write(text + "\n"); p.stdin.flush(); check(what, json.loads(p.stdout.readline())["error"]["code"], -32700)
p.stdin.write(json.dumps([{"jsonrpc": "2.0", "id": i, "method": "ping"} for i in (0, "b")]) + "\n"); p.stdin.flush(); check("a batch", [x["id"] for x in json.loads(p.stdout.readline())], [0, "b"])
check("null arguments", "error" in tool("near", lon=5.3, lat=50.9, radius_m=None, limit=None), False)
check("still alive", ask("ping")["result"], {})
p.stdin.close(); p.wait(10)
print("%d checks, %d bad" % (done, bad)); sys.exit(bool(bad))
