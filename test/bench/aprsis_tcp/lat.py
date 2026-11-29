import sys
def pct(v,p):
    v=sorted(v); k=(len(v)-1)*p/100; f=int(k); c=min(f+1,len(v)-1); return v[f]+(v[c]-v[f])*(k-f)
for m in ["2w-nagle","1w-nagle","2w-nodelay","1w-nodelay"]:
    cli={l.split()[0]:(float(l.split()[1]),l.split()[2]) for l in open(f"{sys.argv[1]}/{m}.cli")}
    srv={l.split()[0]:float(l.split()[1]) for l in open(f"{sys.argv[1]}/{m}.srv")}
    for grp,name in [(None,"all"),("0","single"),("1","burst")]:
        d=[(srv[k]-cli[k][0])*1000 for k in cli if k in srv and (grp is None or cli[k][1]==grp)]
        print(f"{m:11s} {name:6s} n={len(d):3d} p50={pct(d,50):6.1f} p95={pct(d,95):6.1f} p99={pct(d,99):6.1f} max={max(d):6.1f} ms  lost={sum(1 for k in cli if k not in srv)}")
