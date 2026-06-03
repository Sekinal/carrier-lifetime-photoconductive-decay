"""Look at the decay SHAPE: V(t) and dV/dt for a few traces, to decide the model."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

D = Path("/home/ieqr/Desktop/research/Daniel/data/traces")
idxs = [0, 12, 24, 36, 48]
fig, axes = plt.subplots(2, len(idxs), figsize=(4 * len(idxs), 7))
for j, i in enumerate(idxs):
    d = np.load(D / f"{i:02d}.npz")
    t, v = d["t_us"], d["volts"]
    # sort by t, unique
    o = np.argsort(t); t, v = t[o], v[o]
    vs = np.convolve(v, np.ones(9) / 9, "same")
    dvdt = np.gradient(vs, t)
    axes[0, j].plot(t, v, ".", ms=2, alpha=0.5)
    axes[0, j].plot(t, vs, "r-", lw=1)
    axes[0, j].set_title(f"idx {i:02d}")
    axes[0, j].set_xlabel("t (us)"); axes[0, j].set_ylabel("V")
    axes[1, j].plot(t, dvdt, "g-", lw=1)
    axes[1, j].set_xlabel("t (us)"); axes[1, j].set_ylabel("dV/dt")
    # report where steepest descent is vs plateau end
    kmin = np.argmin(dvdt)
    axes[0, j].axvline(t[kmin], color="k", ls="--", lw=0.8)
    print(f"idx {i:02d}: t_range={t.max():.0f}us Vtop~{np.median(v[:20]):.2f} "
          f"Vend~{np.median(v[-20:]):.2f} steepest@t={t[kmin]:.0f}us "
          f"(frac {t[kmin]/t.max():.2f})")
plt.tight_layout()
plt.savefig("/home/ieqr/Desktop/research/Daniel/figures/shape_diag.png", dpi=90)
print("saved figures/shape_diag.png")
