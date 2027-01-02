#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Temperature through the year in the root store AC-BP-RC.

    python3 engineering/calculations/thermal.py [PACK_DIR]

Writes thermal.json beside this file; calc.py reads it. The box is worked out as a round store of the same
floor area, on a grid in radius and depth, stepped implicitly along each in turn. Freezing soil gives off its
heat between 0 and -1 degrees C. The surface of the ground is at air temperature: no snow, no sun.
Takes about ten seconds on four cores.
"""
import hashlib
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))


def run(p, hard=False, covered=True, bottles=0, airing=1.0, kg=None, wet=None, h0=0.08, dt=6 * 3600., years=2, air_test=None, probe=None):
    """Temperature in the store, day by day over the last year, July to June: a list of (day of year, store, air)."""
    c, cl, th = p["controlled"], p["climate"], p["thermal"]
    a, b, t28 = c["in_length"] / 1000, c["in_width"] / 1000, c["board_t"] / 1000
    rise = c["courses_above"] * c["board_h"] / 1000
    depth = c["courses"] * c["board_h"] / 1000 - rise
    wall, lid = c["xps_t"] / 1000, c["xps_lid_layers"] * c["xps_t"] / 1000
    berm, vent, resp, k_soil = 0.6, 2 * th["vent_night"] * airing, 1.0, th["k_soil"]
    kg = c["crate_load"] * 8 if kg is None else kg
    wet = th["soil_water"] if wet is None else wet
    straw, reach, load, cover = (th["cover_t"] / 1000 if covered else 0), th["cover_reach"] / 1000, th["load_day"], th["cover_day"]
    AIR = [cl["air"][m] for m in "jan feb mar apr may jun jul aug sep oct nov dec".split()]
    R, kx = math.sqrt(a * b / math.pi), th["k_xps"]
    def edges(marks,far,h0,g):
        e=sorted(marks); out=[e[0]]
        for p,q in zip(e,e[1:]):
            n=max(1,int(round((q-p)/h0))); out+=[p+(q-p)*i/n for i in range(1,n+1)]
        h=h0
        while out[-1]<far: h*=g; out.append(out[-1]+h)
        return out
    re=edges([0,R,R+0.028,R+0.028+wall],5.0,h0,1.35)
    # z down from rim
    ze=edges([0,rise,rise+max(depth-0.0,0.05)]+[0.1]+[rise+depth+0.05],rise+7.0,h0,1.35)
    nr,nz=len(re)-1,len(ze)-1; rc=[(re[i]+re[i+1])/2 for i in range(nr)]; zc=[(ze[j]+ze[j+1])/2 for j in range(nz)]
    H=rise+depth
    k=[[0]*nz for _ in range(nr)]; C=[[0]*nz for _ in range(nr)]
    for i in range(nr):
        for j in range(nz):
            r,z=rc[i],zc[j]
            top=0 if r<R+0.078+berm else min(rise,(r-R-0.078-berm)/1.5)
            if r<R and z<H: k[i][j]=-1; continue            # store
            if z<top: k[i][j]=-2; continue                 # outside
            k[i][j],C[i][j]=k_soil,th["c_soil"]*1e6
            if R<r<R+0.028 and z<H: k[i][j],C[i][j]=th["k_wood"],0.8e6
            elif R+0.028<r<R+0.028+wall and z<H+0.05: k[i][j],C[i][j]=kx,4.5e4
    T=[[cl["year_mean"]]*nz for _ in range(nr)]; Ts=6.; Cs=kg*3800+30e3+60*1600.; hi=6.;ho=15.
    A_l=math.pi*R*R; U_l=1/(1/hi+lid/kx+t28/th["k_wood"]+1/ho)+0.0
    leak = th["leak"]  # W/K through the lid's joint
    def gr(i,j,i2):
        ra=re[i+1]; A=2*math.pi*ra*(ze[j+1]-ze[j]); ka,kb=k[i][j],k[i2][j]; da,db=(re[i+1]-re[i])/2,(re[i2+1]-re[i2])/2
        if ka==-1 and kb>0: return A/(1/hi+db/kb)
        if kb==-2 and ka>0: return A/(da/ka+1/ho)
        if ka>0 and kb>0: return A/(da/ka+db/kb)
        return 0
    def gz(i,j,j2):
        A=math.pi*(re[i+1]**2-re[i]**2); ka,kb=k[i][j],k[i][j2]; da,db=(ze[j+1]-ze[j])/2,(ze[j2+1]-ze[j2])/2
        if ka==-1 and kb>0: return A/(1/hi+db/kb)
        if ka==-2 and kb>0: return A/(1/ho+db/kb)
        if ka>0 and kb>0: return A/(da/ka+db/kb)
        return 0
    GR=[[gr(i,j,i+1) if i<nr-1 else 0 for j in range(nz)] for i in range(nr)]
    GZ=[[gz(i,j,j+1) if j<nz-1 else 0 for j in range(nz)] for i in range(nr)]
    TOP=[math.pi*(re[i+1]**2-re[i]**2)/(1/ho+(ze[1]-ze[0])/2/k[i][0]) if k[i][0]>0 else 0 for i in range(nr)]
    V=[[math.pi*(re[i+1]**2-re[i]**2)*(ze[j+1]-ze[j])*C[i][j]/dt for j in range(nz)] for i in range(nr)]
    rc_s=straw / th["k_cover"]; cov=lambda i:re[i+1]<=R+0.078+reach+1e-6
    def cut(g,A): return g/(1+g*rc_s/A) if g else 0
    ring=[math.pi*(re[i+1]**2-re[i]**2) for i in range(nr)]
    S=(GR,GZ,TOP); W=([row[:] for row in GR],[row[:] for row in GZ],[cut(TOP[i],ring[i]) if cov(i) else TOP[i] for i in range(nr)])
    for i in range(nr):
        for j in range(nz):
            if j<nz-1 and k[i][j]==-2 and k[i][j+1]>0 and cov(i): W[1][i][j]=cut(GZ[i][j],ring[i])
            if i<nr-1 and k[i][j]>0 and k[i+1][j]==-2 and cov(i): W[0][i][j]=cut(GR[i][j],2*math.pi*re[i+1]*(ze[j+1]-ze[j]))
    LAT=[[(wet*334e6/1.0*math.pi*(re[i+1]**2-re[i]**2)*(ze[j+1]-ze[j])/dt if k[i][j]==k_soil else 0) for j in range(nz)] for i in range(nr)]
    V0=[row[:] for row in V]
    out=[]; n=int(years*365*86400/dt); t0=182*86400.  # year runs July to June
    def tri(a,b,c,d):
        m=len(b); cp=[0]*m; dp=[0]*m
        cp[0]=c[0]/b[0]; dp[0]=d[0]/b[0]
        for q in range(1,m):
            w=b[q]-a[q]*cp[q-1]; cp[q]=c[q]/w; dp[q]=(d[q]-a[q]*dp[q-1])/w
        x=[0]*m; x[-1]=dp[-1]
        for q in range(m-2,-1,-1): x[q]=dp[q]-cp[q]*x[q+1]
        return x
    for s in range(n):
        t=t0+s*dt; d=(t/86400)%365; ta = 0.0
        sr=(t-t0)/(365*86400); 
        # the hard winter is the last one
        last = sr >= years - 1
        m = (d / 365 * 12 - 0.5) % 12
        i0 = int(m)
        ta = AIR[i0] * (1 - m + i0) + AIR[(i0 + 1) % 12] * (m - i0)
        if hard and last and d < 59:
            ta = cl["hard_week"] if 24 <= d < 31 else ta + cl["hard_offset"]
        if air_test:
            ta = air_test(t)
        full=d>=load or d<120
        on=straw>0 and (d>=cover or d<75); rs=straw / th["k_cover"] if on else 0; Ul=1/(1/U_l+rs); GR,GZ,TOP=W if on else S
        q=0
        if full: q=resp*kg/1000*th["heat_kg"]*math.exp(0.15*min(max(Ts,0),10))
        # vents: open in autumn and spring when it is colder outside, by night 3 degrees below the day's mean
        gv=0.05  # two holes of 40 mm
        if full and (d>=load and d<350 or 59<=d<120) and Ts>2 and ta-2<Ts: gv=vent/2
        if bottles and full and Ts < 1.0:      # the rule in operation/operating-guide.md
            q += bottles * 4186 * th["bottle_from"] / 86400
        # half step r, half step z
        num=Cs/dt*Ts+q+(Ul*A_l+leak)*ta+gv*(ta-(2 if gv>0.1 else 0)); den=Cs/dt+Ul*A_l+leak+gv
        if not full: num=1e9*T[0][min(j for j in range(nz) if k[0][j]>0)]; den=1e9
        for i in range(nr):
            for j in range(nz):
                if i<nr-1 and GR[i][j] and k[i][j]==-1: num+=GR[i][j]*T[i+1][j]; den+=GR[i][j]
                if j<nz-1 and GZ[i][j] and k[i][j]==-1: num+=GZ[i][j]*T[i][j+1]; den+=GZ[i][j]
        Ts=num/den
        def val(i,j): return Ts if k[i][j]==-1 else ta if k[i][j]==-2 else T[i][j]
        for i in range(nr):
            for j in range(nz): V[i][j]=V0[i][j]+(LAT[i][j] if -1.0<T[i][j]<=0.05 else 0)
        N=[row[:] for row in T]
        for j in range(nz):
            a_=[];b_=[];c_=[];d_=[]
            for i in range(nr):
                if k[i][j]<0: a_.append(0);b_.append(1);c_.append(0);d_.append(val(i,j));continue
                gl=GR[i-1][j] if i else 0; gg=GR[i][j]; gu=GZ[i][j-1] if j else TOP[i]; gd=GZ[i][j]
                a_.append(-gl);c_.append(-gg);b_.append(V[i][j]+gl+gg)
                e=gu*((val(i,j-1) if j else ta)-T[i][j])+(gd*(val(i,j+1)-T[i][j]) if j<nz-1 else 0)
                # implicit weight for stiff cells
                w=gu+gd; b_[-1]+=w; d_.append(V[i][j]*T[i][j]+e+w*T[i][j])
            x=tri(a_,b_,c_,d_)
            for i in range(nr): N[i][j]=x[i]
        T=N; N=[row[:] for row in T]
        for i in range(nr):
            a_=[];b_=[];c_=[];d_=[]
            for j in range(nz):
                if k[i][j]<0: a_.append(0);b_.append(1);c_.append(0);d_.append(val(i,j));continue
                gl=GR[i-1][j] if i else 0; gg=GR[i][j]; gu=GZ[i][j-1] if j else TOP[i]; gd=GZ[i][j]
                a_.append(-(gu if j else 0));c_.append(-gd);w=gl+gg;b_.append(V[i][j]+gu+gd+w)
                e=(gl*(val(i-1,j)-T[i][j]) if i else 0)+(gg*(val(i+1,j)-T[i][j]) if i<nr-1 else 0)
                d_.append(V[i][j]*T[i][j]+e+w*T[i][j]+(gu*ta if j==0 else 0))
            x=tri(a_,b_,c_,d_)
            for j in range(nz): N[i][j]=x[j]
        T=N
        if last:
            out.append((d, T[nr - 1][min(range(nz), key=lambda j: abs(zc[j] - rise - probe))] if probe else Ts, ta))
    return out, (zc[min(range(nz), key=lambda j: abs(zc[j] - rise - probe))] - rise if probe else (nr, nz))


def plain(node):
    if isinstance(node, dict):
        return node["value"] if "value" in node else {k: plain(x) for k, x in node.items()}
    return node


def exact(p):
    """The same code, far from the store, against the exact answer for a yearly wave in dry soil 1 m down."""
    th, w = p["thermal"], 2 * math.pi / (365 * 86400)
    out, z = run(p, covered=False, wet=0, years=4, air_test=lambda t: 6.3 + 11 * math.cos(w * t), probe=1.0)
    damp = z / math.sqrt(2 * th["k_soil"] / (th["c_soil"] * 1e6) / w)
    return z, max(x[1] for x in out), 6.3 + 11 * math.exp(-damp), min(x[1] for x in out), 6.3 - 11 * math.exp(-damp)


CASES = [("normal", "normal winter, covered", {}), ("bare", "normal winter, no cover", {"covered": False}), ("unaired", "normal winter, covered, lids never propped in autumn", {"airing": 0.05}), ("half", "normal winter, covered, half full", {"kg": 60}),
         ("dry", "normal winter, covered, dry soil", {"wet": 0.1}), ("hard", "hard winter, covered", {"hard": True}),
         ("hard_bottles", "hard winter, covered, warm bottles", {"hard": True, "bottles": True}), ("hard_dry", "hard winter, covered, warm bottles, dry soil", {"hard": True, "bottles": True, "wet": 0.1}),
         ("fine", "normal winter, covered; finer grid and half the time step", {"h0": 0.05, "dt": 3 * 3600.})]
MONTHS = [("Oct", 273, 304), ("Nov", 304, 334), ("Dec", 334, 365), ("Jan", 0, 31), ("Feb", 31, 59), ("Mar", 59, 90), ("Apr", 90, 120)]


def main(argv):
    pack = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(HERE, "..", ".."))
    with open(os.path.join(pack, "design", "parameters.json"), "rb") as f:
        raw = f.read()
    p = plain(json.loads(raw.decode("utf-8")))
    res = {"parameters_sha256_12": hashlib.sha256(raw).hexdigest()[:12], "cases": {}}
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        soil = pool.submit(exact, p)
        jobs = [pool.submit(run, p, **dict(kw, bottles=p["thermal"]["bottles"] if kw.get("bottles") else 0)) for _, _, kw in CASES]
        runs, soil = [x.result()[0] for x in jobs], soil.result()
    for (key, title, kw), out in zip(CASES, runs):
        month = {m: round(sum(x[1] for x in out if a <= x[0] < b) / sum(1 for x in out if a <= x[0] < b), 1) for m, a, b in MONTHS}
        cold = [x[1] for x in out if x[0] >= p["thermal"]["load_day"] or x[0] < 90]
        res["cases"][key] = {"title": title, "months": month, "lowest": round(min(cold), 1), "days_below_zero": round(sum(1 for x in cold if x < 0) * (kw.get("dt", 21600.) / 86400))}
        print("%-60s %s | lowest %.1f" % (title, " ".join("%s %.1f" % (k, x) for k, x in month.items()), min(cold)))
    z, hi, hi0, lo, lo0 = soil
    res["exact"] = {"depth_m": round(z, 2), "highest": round(hi, 1), "highest_exact": round(hi0, 1), "lowest": round(lo, 1), "lowest_exact": round(lo0, 1)}
    print("soil %.2f m down, no store: %.1f to %.1f; exact %.1f to %.1f" % (z, lo, hi, lo0, hi0))
    with open(os.path.join(HERE, "thermal.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
