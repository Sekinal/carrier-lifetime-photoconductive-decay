"""Analyze tau(T): trend, Arrhenius activation energy, and the chopper-shoulder
control test. Uses polars for wrangling, matplotlib for figures.
"""
import numpy as np
import polars as pl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
import style
style.use()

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
fig, ax = plt.subplots(1, 2, figsize=(13, 5.4))
fig.subplots_adjust(top=0.80, wspace=0.28, left=0.07, right=0.965, bottom=0.13)

# (a) tau vs T, colored by regime, shoulder control on twin axis
ax2 = ax[0].twinx()
ax2.grid(False)
ax2.fill_between([-52, -24], shoulder.mean() - shoulder.std(),
                 shoulder.mean() + shoulder.std(), color=style.FAINT, alpha=0.18, zorder=0)
ax2.plot(T_C, shoulder, "s", ms=3.5, color=style.FAINT, alpha=0.85, zorder=1)
ax2.axhline(shoulder.mean(), color=style.FAINT, ls=(0, (4, 3)), lw=1.2)
ax2.set_ylabel("chopper shoulder  (µs)", color=style.FAINT)
ax2.set_ylim(0, 760); ax2.tick_params(axis="y", labelcolor=style.FAINT)
ax2.spines["right"].set_visible(True); ax2.spines["right"].set_color(style.FAINT)
ax2.annotate(f"chopper turn-off ≈ {shoulder.mean():.0f} µs\n(temperature-independent)",
             xy=(-37, shoulder.mean()), xytext=(-37, 300), color=style.FAINT,
             fontsize=9.5, ha="center", va="bottom")

style.dot(ax[0], T_C[regA], tau[regA], style.COLD, label="regime A · lower laser signal")
style.dot(ax[0], T_C[regB], tau[regB], style.WARM, label="regime B · higher laser signal")
ax[0].scatter(T_C[~good], tau[~good], s=46, marker="x", color=style.FAINT,
              linewidths=1.4, zorder=3, label="excluded (low R² / idx 26)")
ax[0].set_xlabel("temperature  (°C)"); ax[0].set_ylabel("carrier lifetime  τ  (µs)")
ax[0].set_title("Lifetime vs temperature")
ax[0].set_xlim(-52, -24); ax[0].set_ylim(230, 400)
ax[0].legend(loc="upper left", fontsize=9.5)
ax[0].set_zorder(ax2.get_zorder() + 1); ax[0].patch.set_visible(False)

# (b) tau vs signal amplitude -> the real driver (injection)
# faint trend line
z = np.polyfit(S[good], tau[good], 1)
xs = np.linspace(S[good].min(), S[good].max(), 50)
ax[1].plot(xs, np.polyval(z, xs), "-", color=style.INK, lw=1.2, alpha=0.35, zorder=1)
style.dot(ax[1], S[regA], tau[regA], style.COLD, label="regime A")
style.dot(ax[1], S[regB], tau[regB], style.WARM, label="regime B")
ax[1].set_xlabel("photo-signal amplitude  ∝  injection level  (V)")
ax[1].set_ylabel("carrier lifetime  τ  (µs)")
ax[1].set_title("Lifetime vs injection level")
ax[1].legend(loc="upper left", fontsize=9.5)
ax[1].annotate(f"r = {corr_tS:.2f}", xy=(0.96, 0.07), xycoords="axes fraction",
               ha="right", fontsize=14, fontweight="bold", color=style.INK)
ax[0].annotate(f"r = {corr_tT:.2f}", xy=(0.96, 0.07), xycoords="axes fraction",
               ha="right", fontsize=14, fontweight="bold", color=style.INK)

style.titles(fig,
             "Carrier lifetime is set by injection, not temperature",
             "Photoconductive decay · Si solar cell · 223–247 K · τ from the exponential body of the decay")
plt.savefig(FIG / "tau_vs_T.png")
print("saved figures/tau_vs_T.png")
print(f"regime A: tau={tau[regA].mean():.0f}+-{tau[regA].std():.0f}us @ {T_K[regA].mean():.0f}K, S={S[regA].mean():.2f}")
print(f"regime B: tau={tau[regB].mean():.0f}+-{tau[regB].std():.0f}us @ {T_K[regB].mean():.0f}K, S={S[regB].mean():.2f}")

# =========================== FIGURE 2: controls ===========================
fig, ax = plt.subplots(1, 3, figsize=(14.5, 4.8))
fig.subplots_adjust(top=0.74, wspace=0.30, left=0.055, right=0.975, bottom=0.14)

ax[0].fill_between([-52, -24], shoulder.mean() - shoulder.std(),
                   shoulder.mean() + shoulder.std(), color=style.ORANGE, alpha=0.12)
ax[0].axhline(shoulder.mean(), color=style.ORANGE, ls=(0, (4, 3)), lw=1.4,
              label=f"{shoulder.mean():.0f} ± {shoulder.std():.0f} µs")
style.dot(ax[0], T_C, shoulder, style.ORANGE)
ax[0].set_xlabel("temperature  (°C)"); ax[0].set_ylabel("shoulder width  (µs)")
ax[0].set_title("Chopper turn-off"); ax[0].set_ylim(0, 300); ax[0].set_xlim(-52, -24)
ax[0].legend(loc="lower right")
ax[0].annotate("flat → mechanical, not thermal", xy=(0.5, 0.12),
               xycoords="axes fraction", ha="center", color=style.MUTED, fontsize=9.5)

style.dot(ax[1], T_C[regA], S[regA], style.COLD)
style.dot(ax[1], T_C[regB], S[regB], style.WARM)
ax[1].set_xlabel("temperature  (°C)"); ax[1].set_ylabel("photo-signal amplitude  (V)")
ax[1].set_title("Injection level"); ax[1].set_xlim(-52, -24)
ax[1].annotate("step at idx 15\n(setup change)", xy=(-42.3, 4.27),
               xytext=(-48, 4.40), fontsize=9.5, color=style.MUTED,
               arrowprops=dict(arrowstyle="->", color=style.MUTED, lw=1.1))

style.dot(ax[2], T_C, r2, style.PURPLE)
ax[2].axhline(0.95, color=style.FAINT, ls=(0, (4, 3)), lw=1.1)
ax[2].set_xlabel("temperature  (°C)"); ax[2].set_ylabel("fit  R²")
ax[2].set_title("Fit quality"); ax[2].set_ylim(0.88, 1.0); ax[2].set_xlim(-52, -24)

style.titles(fig, "Control checks",
             "The shoulder is constant (chopper); the amplitude steps with the setup; the exponential body fits well",
             y=0.985)
plt.savefig(FIG / "controls.png")
print("saved figures/controls.png")

# write summary
with open(FIG.parent / "data" / "analysis_summary.txt", "w") as f:
    f.write(f"n points: {good.sum()} good / {len(df)} total\n")
    f.write(f"tau range: {tau.min():.0f}-{tau.max():.0f} us (median {np.median(tau):.0f})\n")
    f.write(f"Arrhenius Ea = {Ea*1000:.1f} meV (tau0={tau0*1e6:.1f} us, R2={arr_r2:.3f})\n")
    f.write(f"shoulder = {shoulder.mean():.0f} +/- {shoulder.std():.0f} us; corr(shoulder,T)={cc:+.2f}\n")
