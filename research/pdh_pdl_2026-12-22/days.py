"""Day OHLC of NIFTY from the recorded ticks (sid 13) and from the option history's spot column."""
import gzip, csv, glob, os, datetime as dt
B = "/Users/rajesh/Developer/DhanAlgoBackendV2/data"
def tick_files():
    f = {}
    for d in [f"{B}/recordings", f"{B}/server/research_recordings", f"{B}/server/recordings"]:
        for p in glob.glob(f"{d}/ticks-*.csv.gz"):
            day = os.path.basename(p)[6:16]
            if os.path.getsize(p) > 1000 and (day not in f or os.path.getsize(p) > os.path.getsize(f[day])):
                f[day] = p
    return dict(sorted(f.items()))
def ist(ms): return dt.datetime.utcfromtimestamp(ms/1000) + dt.timedelta(hours=5, minutes=30)
if __name__ == "__main__":
    for day, p in tick_files().items():
        xs = []
        with gzip.open(p, "rt") as fh:
            for r in csv.DictReader(fh):
                if r["sid"] == "13":
                    t = ist(int(r["recv_ms"]))
                    if (9,15) <= (t.hour, t.minute) < (15,30): xs.append((t, float(r["ltp"])))
        if not xs: print(day, "no nifty"); continue
        v = [x for _, x in xs]
        print(day, xs[0][0].time(), xs[-1][0].time(), "O", v[0], "H", max(v), "L", min(v), "C", v[-1], len(v))
    for p in sorted(glob.glob(f"{B}/server/history/nifty_1m/2026-1[12]-*.csv.gz"))[-14:]:
        sp = {}
        with gzip.open(p, "rt") as fh:
            for r in csv.DictReader(fh): sp[int(r["ts"])] = float(r["spot"])
        v = [sp[k] for k in sorted(sp)]
        print("hist", os.path.basename(p)[:10], "H", max(v), "L", min(v), "C", v[-1], len(v))
