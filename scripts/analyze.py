"""Analyze tau(T): trend, Arrhenius activation energy, and the chopper-shoulder
control test. Uses polars for wrangling, matplotlib for figures.
"""
import numpy as np
import polars as pl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

FIG = Path("/home/ieqr/Desktop/research/Daniel/figures")
df = pl.read_csv("/home/ieqr/Desktop/research/Daniel/data/lifetimes.csv")

KB_EV = 8.617333e-5  # eV/K
T_K = df["T_K"].to_numpy()
tau = df["tau"].to_numpy()
tau_nl = df["tau_nl"].to_numpy()
T_C = df["T_C"].to_numpy()
shoulder = df["shoulder_us"].to_numpy()
S = df["S"].to_numpy()
r2 = df["tau_r2"].to_numpy()

# quality flag: drop very low R2 or the known-bad idx 26
idxs = df["idx"].to_numpy()
good = (r2 > 0.95) & (idxs != 26)

# ---------- Arrhenius fit: ln(tau) = ln(tau0) + (Ea/kB)(1/T) ----------
x = 1.0 / T_K[good]
y = np.log(tau[good] * 1e-6)            # seconds
A = np.vstack([x, np.ones_like(x)]).T
(slope, intercept), *_ = np.linalg.lstsq(A, y, rcond=None)
Ea = slope * KB_EV                      # eV (slope = Ea/kB)
tau0 = np.exp(intercept)
pred = A @ np.array([slope, intercept])
ss_res = np.sum((y - pred) ** 2); ss_tot = np.sum((y - y.mean()) ** 2)
arr_r2 = 1 - ss_res / ss_tot

print(f"Arrhenius: Ea = {Ea*1000:.1f} meV, tau0 = {tau0*1e6:.1f} us  (R2={arr_r2:.3f})")
print(f"tau range: {tau.min():.0f}-{tau.max():.0f} us, median {np.median(tau):.0f}")
print(f"shoulder: {shoulder.mean():.0f} +/- {shoulder.std():.0f} us (T-independent control)")
# correlation of shoulder with T (should be ~0 if it's the chopper)
cc = np.corrcoef(T_K, shoulder)[0, 1]
print(f"corr(shoulder, T) = {cc:+.2f}   corr(tau, T) = {np.corrcoef(T_K[good], tau[good])[0,1]:+.2f}")

# two injection regimes (setup change at idx 15 ~ 11:51)
regA = good & (idxs < 15)
regB = good & (idxs >= 15)
corr_tS = np.corrcoef(tau[good], S[good])[0, 1]
corr_tT = np.corrcoef(tau[good], T_K[good])[0, 1]

# =========================== FIGURE 1: main result ===========================
fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.8))
# (a) tau vs T, colored by regime, shoulder control on twin axis
ax[0].plot(T_C[regA], tau[regA], "o", ms=6, color="tab:blue",
           label="regime A (idx 0–14, low signal)")
ax[0].plot(T_C[regB], tau[regB], "o", ms=6, color="tab:red",
           label="regime B (idx 15–48, high signal)")
ax[0].plot(T_C[~good], tau[~good], "x", ms=7, color="0.6", label="excluded")
ax[0].set_xlabel("Temperature (°C)"); ax[0].set_ylabel("carrier lifetime τ (µs)")
ax[0].set_title("τ vs temperature  (corr τ,T = %.2f)" % corr_tT)
ax[0].grid(alpha=0.3); ax[0].legend(fontsize=8, loc="upper left")
ax2 = ax[0].twinx()
ax2.plot(T_C, shoulder, "s", ms=3, color="0.5", alpha=0.5)
ax2.set_ylabel("chopper shoulder (µs)  [T-independent]", color="0.4")
ax2.set_ylim(0, 700); ax2.tick_params(axis="y", labelcolor="0.4")
ax2.axhline(shoulder.mean(), color="0.5", ls="--", lw=0.8)

# (b) tau vs signal amplitude -> the real driver (injection)
ax[1].plot(S[regA], tau[regA], "o", ms=6, color="tab:blue", label="regime A")
ax[1].plot(S[regB], tau[regB], "o", ms=6, color="tab:red", label="regime B")
ax[1].set_xlabel("photo-signal amplitude ∝ injection (V)")
ax[1].set_ylabel("carrier lifetime τ (µs)")
ax[1].set_title("τ vs injection level  (corr τ,S = %.2f)" % corr_tS)
ax[1].grid(alpha=0.3); ax[1].legend(fontsize=8)
plt.tight_layout()
plt.savefig(FIG / "tau_vs_T.png", dpi=110)
print("saved figures/tau_vs_T.png")
print(f"regime A: tau={tau[regA].mean():.0f}+-{tau[regA].std():.0f}us @ {T_K[regA].mean():.0f}K, S={S[regA].mean():.2f}")
print(f"regime B: tau={tau[regB].mean():.0f}+-{tau[regB].std():.0f}us @ {T_K[regB].mean():.0f}K, S={S[regB].mean():.2f}")

# =========================== FIGURE 2: controls ===========================
fig, ax = plt.subplots(1, 3, figsize=(14, 4))
ax[0].plot(T_C, shoulder, "s", ms=4, color="tab:red")
ax[0].axhline(shoulder.mean(), color="k", ls="--", lw=1,
              label=f"mean {shoulder.mean():.0f}±{shoulder.std():.0f} µs")
ax[0].set_xlabel("T (°C)"); ax[0].set_ylabel("shoulder width (µs)")
ax[0].set_title("Chopper turn-off (T-independent)"); ax[0].set_ylim(0, 300)
ax[0].legend(fontsize=8); ax[0].grid(alpha=0.3)

ax[1].plot(T_C, S, "o", ms=4, color="tab:green")
ax[1].set_xlabel("T (°C)"); ax[1].set_ylabel("signal amplitude ΔV·scale (V)")
ax[1].set_title("Photo-signal amplitude (∝ injection)"); ax[1].grid(alpha=0.3)

ax[2].plot(T_C, r2, "o", ms=4, color="tab:purple")
ax[2].set_xlabel("T (°C)"); ax[2].set_ylabel("fit R²")
ax[2].set_title("Single-exp body fit quality"); ax[2].set_ylim(0.85, 1.0)
ax[2].grid(alpha=0.3)
plt.tight_layout()
plt.savefig(FIG / "controls.png", dpi=110)
print("saved figures/controls.png")

# write summary
with open(FIG.parent / "data" / "analysis_summary.txt", "w") as f:
    f.write(f"n points: {good.sum()} good / {len(df)} total\n")
    f.write(f"tau range: {tau.min():.0f}-{tau.max():.0f} us (median {np.median(tau):.0f})\n")
    f.write(f"Arrhenius Ea = {Ea*1000:.1f} meV (tau0={tau0*1e6:.1f} us, R2={arr_r2:.3f})\n")
    f.write(f"shoulder = {shoulder.mean():.0f} +/- {shoulder.std():.0f} us; corr(shoulder,T)={cc:+.2f}\n")
