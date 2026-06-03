"""Fit each photoconductive-decay trace and extract the carrier lifetime tau.

Physics (reference slide):  v_o(t) = V1 + dV * exp(-t/tau_p)
The measured fall is SIGMOIDAL: the mechanical fan chopper turns the laser off over
a finite time, so the top of the decay is a rounded "shoulder" (the optical turn-off
convolved into the signal). The genuine recombination is the exponential BODY between
the shoulder and the baseline.

Robust extraction (level-crossing based, immune to plateau length / edge smoothing):
  vtop = 98th pct, v1 = 2nd pct, S = vtop - v1, u = (v-v1)/S
  fit ln(u) vs t over the body u in [U_LO, U_HI]  ->  tau (carrier lifetime)
Also report shoulder width (u: 0.95 -> 0.70) which should be ~constant if it is the
temperature-independent chopper turn-off, and a single-exponential cross-check.
"""
import numpy as np
from pathlib import Path
from scipy.optimize import curve_fit
import polars as pl

D = Path("/home/ieqr/Desktop/research/Daniel/data/traces")
TEMP = pl.read_csv("/home/ieqr/Desktop/research/Daniel/data/temperatures.csv")

U_HI, U_LO = 0.70, 0.10          # exponential-body window (normalized)


def prep(i):
    d = np.load(D / f"{i:02d}.npz")
    t, v = d["t_us"], d["volts"]
    o = np.argsort(t)
    t, v = t[o], v[o]
    tu = np.unique(np.round(t, 1))
    vv = np.array([v[np.round(t, 1) == tt].mean() for tt in tu])
    if len(vv) >= 7:
        vv = np.convolve(vv, np.ones(5) / 5, "same")
    return tu, vv


def last_cross_down(t, u, level):
    """Last time u is >= level (after which it stays below): robust onset of decay."""
    idx = np.where(u >= level)[0]
    if len(idx) == 0:
        return t[0]
    return t[idx[-1]]


def first_cross_down(t, u, level, after_t):
    idx = np.where((u <= level) & (t >= after_t))[0]
    if len(idx) == 0:
        return t[-1]
    return t[idx[0]]


def extract(i):
    t, v = prep(i)
    vtop = np.percentile(v, 98)
    v1 = np.percentile(v, 2)
    S = vtop - v1
    if S < 0.5:
        return None
    u = (v - v1) / S
    # Isolate the FIRST (main) decay: find where it first reaches the baseline, then
    # take the shoulder onset as the last time u>=U_HI before that. This ignores any
    # spurious late bumps from trace-tracking drift.
    t_end = first_cross_down(t, u, U_LO, t[0])
    pre = t <= t_end
    hi_idx = np.where((u >= U_HI) & pre)[0]
    t_hi = t[hi_idx[-1]] if len(hi_idx) else t[0]
    t_lo = t_end
    win = (t >= t_hi) & (t <= t_lo) & (u > 0.04)
    if win.sum() < 5:
        return None
    # log-linear fit on the body
    tt, uu = t[win], u[win]
    A = np.vstack([tt, np.ones_like(tt)]).T
    sol, *_ = np.linalg.lstsq(A, np.log(uu), rcond=None)
    slope = sol[0]
    tau = -1.0 / slope if slope < 0 else np.nan
    # R^2 of the log-linear fit (straightness of the body in semilog)
    pred = A @ sol
    ss_res = np.sum((np.log(uu) - pred) ** 2)
    ss_tot = np.sum((np.log(uu) - np.log(uu).mean()) ** 2)
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
    # shoulder width (chopper turn-off proxy): time from u=0.95 to u=0.70
    hi95 = np.where((u >= 0.95) & (t <= t_hi))[0]
    t95 = t[hi95[-1]] if len(hi95) else t_hi
    shoulder = t_hi - t95
    # single-exponential cross-check over the body+below (nonlinear, V1 free)
    tau_nl = np.nan
    fm = (t >= t_hi) & (u > 0.03)
    try:
        def f1(x, C, Amp, ta):
            return C + Amp * np.exp(-(x - t_hi) / ta)
        po, _ = curve_fit(f1, t[fm], v[fm], p0=[v1, U_HI * S, max(tau, 100)],
                          maxfev=20000, bounds=([-1, 0, 5], [4, 25, 6000]))
        tau_nl = po[2]
    except Exception:
        pass
    return dict(idx=i, vtop=float(vtop), v1=float(v1), S=float(S),
                t_hi=float(t_hi), t_lo=float(t_lo), n_body=int(win.sum()),
                tau=float(tau), tau_r2=float(r2), tau_nl=float(tau_nl),
                shoulder_us=float(shoulder))


def main():
    rows = []
    for i in range(49):
        m = extract(i)
        if m is None:
            print(f"{i:02d}: FAIL")
            continue
        Tc = TEMP.filter(pl.col("idx") == i)["T_C"][0]
        m["T_C"] = float(Tc)
        m["T_K"] = float(Tc + 273.15)
        rows.append(m)
        print(f"{i:02d} T={Tc:7.2f} tau={m['tau']:6.1f} (R2={m['tau_r2']:.3f}) "
              f"tau_nl={m['tau_nl']:6.1f} shoulder={m['shoulder_us']:5.0f} "
              f"n={m['n_body']}")
    df = pl.DataFrame(rows).sort("T_K")
    df.write_csv("/home/ieqr/Desktop/research/Daniel/data/lifetimes.csv")
    print(f"\nsaved data/lifetimes.csv (n={len(df)})")
    print("tau median=%.0f  shoulder median=%.0f us  shoulder std=%.0f" %
          (df["tau"].median(), df["shoulder_us"].median(), df["shoulder_us"].std()))


if __name__ == "__main__":
    main()
