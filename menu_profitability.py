"""
Menu profitability & menu-engineering analysis.

Steps
  1. Cost every dish from its recipe
     (plate cost = Σ qty × ingredient cost ÷ yield, so trimming and wastage count)
  2. Compute gross profit (GP) per plate, GP %, and total GP from sales
  3. Classify each item with the menu-engineering matrix
     (Kasavana & Smith), within its category:
        Popularity    = item's share of category units vs. 70% of the fair share
        Profitability = item's GP per plate vs. the category's weighted average
        ┌──────────────┬────────────────────┬────────────────────┐
        │              │ High profitability │ Low profitability  │
        ├──────────────┼────────────────────┼────────────────────┤
        │ High popular │ STAR               │ PLOWHORSE          │
        │ Low popular  │ PUZZLE             │ DOG                │
        └──────────────┴────────────────────┴────────────────────┘
  4. Simulate a price change on Plowhorses to show the GP impact
  5. Export results to output/ (CSV + Excel + chart)

Usage:
    python menu_profitability.py
    python menu_profitability.py --price-uplift 0.08
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
DATA, OUT = ROOT / "data", ROOT / "output"

ACTIONS = {
    "Star": "Keep recipe & price; feature prominently on the menu",
    "Plowhorse": "Popular but low margin: re-engineer recipe or raise price slightly",
    "Puzzle": "High margin but slow: reposition, rename, staff upselling",
    "Dog": "Low on both: remove or replace",
}


def load():
    ing = pd.read_csv(DATA / "ingredients.csv")
    menu = pd.read_csv(DATA / "menu.csv")
    rec = pd.read_csv(DATA / "recipes.csv")
    sales = pd.read_csv(DATA / "sales.csv")
    return ing, menu, rec, sales


def plate_costs(ing, rec):
    r = rec.merge(ing, on="ingredient", how="left", validate="many_to_one")
    missing = r[r["cost_per_unit"].isna()]["ingredient"].unique()
    if len(missing):
        raise ValueError(f"Ingredients without a cost: {list(missing)}")
    r["line_cost"] = r["qty_per_portion"] * r["cost_per_unit"] / r["yield_pct"]
    return r.groupby("item", as_index=False)["line_cost"].sum().rename(columns={"line_cost": "plate_cost"})


def analyse(ing, menu, rec, sales):
    qty = sales.groupby("item", as_index=False)["qty_sold"].sum()
    df = menu.merge(plate_costs(ing, rec), on="item").merge(qty, on="item")

    df["gp_per_plate"] = df["menu_price"] - df["plate_cost"]
    df["gp_pct"] = df["gp_per_plate"] / df["menu_price"]
    df["food_cost_pct"] = 1 - df["gp_pct"]
    df["revenue"] = df["menu_price"] * df["qty_sold"]
    df["total_gp"] = df["gp_per_plate"] * df["qty_sold"]
    df["mix_pct"] = df["qty_sold"] / df["qty_sold"].sum()

    # Menu engineering is done within each category, so naans are
    # compared with naans, not with mutton curries.
    out = []
    for _, g in df.groupby("category"):
        g = g.copy()
        popularity_threshold = 0.7 * (1 / len(g))
        avg_gp = g["total_gp"].sum() / g["qty_sold"].sum()     # weighted average
        g["cat_mix_pct"] = g["qty_sold"] / g["qty_sold"].sum()
        g["popularity_index"] = g["cat_mix_pct"] / popularity_threshold   # >= 1 = popular
        g["profit_index"] = g["gp_per_plate"] / avg_gp                   # >= 1 = profitable
        g["high_popularity"] = g["popularity_index"] >= 1
        g["high_profit"] = g["profit_index"] >= 1
        out.append(g)
    df = pd.concat(out)

    df["class"] = df.apply(lambda r: ("Star" if r.high_profit else "Plowhorse") if r.high_popularity
                           else ("Puzzle" if r.high_profit else "Dog"), axis=1)
    df["action"] = df["class"].map(ACTIONS)
    return df.sort_values(["category", "total_gp"], ascending=[True, False]).reset_index(drop=True)


def price_simulation(df, uplift, volume_drop=0.03):
    """Raise Plowhorse prices by `uplift`, assume a small volume drop."""
    sim = df.copy()
    mask = sim["class"] == "Plowhorse"
    sim.loc[mask, "menu_price"] = (sim.loc[mask, "menu_price"] * (1 + uplift)).round(-1)
    sim.loc[mask, "qty_sold"] = (sim.loc[mask, "qty_sold"] * (1 - volume_drop)).round()
    sim["total_gp"] = (sim["menu_price"] - sim["plate_cost"]) * sim["qty_sold"]
    return df["total_gp"].sum(), sim["total_gp"].sum(), mask.sum()


def chart(df, path):
    colors = {"Star": "#2a9d8f", "Plowhorse": "#f2b134", "Puzzle": "#5b8def", "Dog": "#d1495b"}
    # nudge labels that would otherwise overlap
    offsets = {"Paneer Tikka": (-66, 6), "Butter Chicken": (6, 7), "Mixed Veg Curry": (8, -1),
               "Rasmalai": (6, 4), "Mushroom Galouti": (-30, 8)}
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.axvline(1, color="#888", lw=1, ls="--")
    ax.axhline(1, color="#888", lw=1, ls="--")
    for cls, g in df.groupby("class"):
        ax.scatter(g["popularity_index"], g["profit_index"], s=g["total_gp"] / 2000,
                   c=colors[cls], label=cls, edgecolor="white", linewidth=.8)
    for _, r in df.iterrows():
        ax.annotate(r["item"], (r["popularity_index"], r["profit_index"]),
                    fontsize=7.5, xytext=offsets.get(r["item"], (6, 3)), textcoords="offset points", color="#333")
    x_max, y_max = df["popularity_index"].max() * 1.1, df["profit_index"].max() * 1.1
    for x, y, label in [(1.02, y_max * .98, "STARS"), (x_max * .98, df["profit_index"].min() * .82, "PLOWHORSES"),
                        (0.02, y_max * .98, "PUZZLES"), (0.02, df["profit_index"].min() * .82, "DOGS")]:
        ax.text(x, y, label, fontsize=11, fontweight="bold", color="#bbb",
                ha="right" if label == "PLOWHORSES" else "left", va="top" if y > 1 else "bottom")
    ax.set_xlim(0, x_max)
    ax.set_ylim(df["profit_index"].min() * .8, y_max)
    ax.set_xlabel("Popularity index  (item's share of category sales ÷ 70% of fair share)")
    ax.set_ylabel("Profitability index  (GP per plate ÷ category weighted-average GP)")
    ax.set_title("Menu engineering matrix  ·  bubble size = total gross profit", loc="left", fontsize=12)
    ax.grid(alpha=.2)
    ax.spines[["top", "right"]].set_visible(False)
    handles = [plt.Line2D([], [], marker="o", ls="", color=c, markersize=9, label=k) for k, c in colors.items()]
    ax.legend(handles=handles, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=90)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--price-uplift", type=float, default=0.05,
                    help="price increase to test on Plowhorse items (default 5%%)")
    args = ap.parse_args()

    df = analyse(*load())
    OUT.mkdir(exist_ok=True)

    cols = ["category", "item", "menu_price", "plate_cost", "gp_per_plate", "gp_pct",
            "qty_sold", "revenue", "total_gp", "class", "action"]
    df[cols].round(2).to_csv(OUT / "menu_analysis.csv", index=False)
    with pd.ExcelWriter(OUT / "menu_analysis.xlsx") as xw:
        df[cols].round(2).to_excel(xw, sheet_name="Item Analysis", index=False)
        (df.groupby("category")[["revenue", "total_gp", "qty_sold"]].sum()
           .assign(gp_pct=lambda t: t.total_gp / t.revenue).round(2)
           .to_excel(xw, sheet_name="Category Summary"))
    chart(df, OUT / "menu_engineering_matrix.png")

    before, after, n = price_simulation(df, args.price_uplift)
    total_rev = df["revenue"].sum()
    print(f"Items analysed       : {len(df)}")
    print(f"Revenue (3 months)   : ₹{total_rev:,.0f}")
    print(f"Gross profit         : ₹{before:,.0f}  ({before / total_rev:.1%})")
    print("Classification       :", df["class"].value_counts().to_dict())
    print(f"Price test           : +{args.price_uplift:.0%} on {n} Plowhorse items "
          f"(assuming 3% volume drop) -> GP ₹{after:,.0f} ({after / before - 1:+.1%})")
    print(f"Outputs written to   : {OUT}/")


if __name__ == "__main__":
    main()
