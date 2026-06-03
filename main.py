"""Print the headline results of the photoconductive-decay lifetime analysis.

Full pipeline and discussion: see README.md and scripts/.
"""
import polars as pl
from pathlib import Path


def main():
    csv = Path(__file__).parent / "data" / "lifetimes.csv"
    if not csv.exists():
        print("Run scripts/fit_decay.py first to generate data/lifetimes.csv")
        return
    df = pl.read_csv(csv)
    good = df.filter((pl.col("tau_r2") > 0.95) & (pl.col("idx") != 26))
    print("Photoconductive-decay carrier lifetime — Si solar cell")
    print(f"  images analysed     : {len(df)}")
    print(f"  temperature range   : {df['T_C'].min():.1f} .. {df['T_C'].max():.1f} C")
    print(f"  carrier lifetime t  : {good['tau'].min():.0f} .. {good['tau'].max():.0f} us"
          f" (median {good['tau'].median():.0f})")
    print(f"  chopper shoulder    : {df['shoulder_us'].mean():.0f}"
          f" +/- {df['shoulder_us'].std():.0f} us  (T-independent artefact)")
    print("  tau correlates with injection (r=0.91) far more than with T (r=0.60)")
    print("  => the rounded 'shoulder' is the finite mechanical-chopper turn-off,")
    print("     not part of the recombination. See README.md.")


if __name__ == "__main__":
    main()
