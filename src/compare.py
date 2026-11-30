import re
import sys
from pathlib import Path

import fitz
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs"

EMBER_CSV = RAW / "ember" / "release_generation_monthly_global.csv"
EEHC_CSV = ROOT / "data" / "eehc_generation.csv"

FYS = ["2018/19", "2019/20", "2020/21", "2021/22", "2022/23", "2023/24"]
CATEGORIES = ["total", "hydro", "wind_solar", "other"]


def fy_label(date):
    start = date.year if date.month >= 7 else date.year - 1
    return f"{start}/{str(start + 1)[2:]}"


def ember_by_fy():
    m = pd.read_csv(EMBER_CSV)
    m = m[m["Area"] == "Egypt"].copy()
    m["Date"] = pd.to_datetime(m["Date"])
    m["fy"] = m["Date"].map(fy_label)
    m = m[m["fy"].isin(FYS)]
    sources = ["Total generation", "Hydro", "Wind", "Solar"]
    wide = m[m["Electricity source"].isin(sources)].pivot_table(
        index=["fy", "Date"], columns="Electricity source", values="Generation (TWh)"
    )
    months = wide.groupby(level="fy").size()
    if (months != 12).any():
        sys.exit(f"Ember months per fiscal year are not all 12:\n{months}")
    fy = wide.groupby(level="fy").sum()
    out = pd.DataFrame(index=fy.index)
    out["total"] = fy["Total generation"]
    out["hydro"] = fy["Hydro"]
    out["wind_solar"] = fy["Wind"] + fy["Solar"]
    out["other"] = out["total"] - out["hydro"] - out["wind_solar"]
    return out


def normalise(token):
    return re.sub(r"[,’'’()]", "", token)


def page_tokens(report_file, page):
    doc = fitz.open(RAW / "eehc" / report_file)
    return {normalise(t) for t in re.split(r"\s+", doc[page - 1].get_text()) if t}


def check_eehc(rows):
    problems = []
    tokens = {}
    text_rows = rows[rows["source_type"] == "text"]
    for r in text_rows.itertuples():
        key = (r.report_file, r.page)
        if key not in tokens:
            tokens[key] = page_tokens(*key)
        if normalise(r.value_as_printed) not in tokens[key]:
            problems.append(f"{r.report_file} p{r.page} {r.fy} {r.item}: '{r.value_as_printed}' not found on page")
    parts = rows[(rows["item"] != "total") & (rows["in_sum"] == 1)].groupby(["report_file", "fy"])["gwh"].sum()
    totals = rows[rows["item"] == "total"].set_index(["report_file", "fy"])["gwh"]
    for key, total in totals.items():
        gap = parts.get(key, 0.0) - total
        if abs(gap) > 1.0:
            problems.append(f"{key}: components sum to {parts.get(key, 0.0):.1f} GWh, total is {total:.1f} GWh")
    return problems, len(text_rows), len(rows) - len(text_rows)


def eehc_by_fy(rows):
    latest = rows.groupby("fy")["report_fy"].max()
    use = rows[rows["report_fy"] == rows["fy"].map(latest)]
    wide = use.pivot_table(index="fy", columns="item", values="gwh", aggfunc="sum") / 1000.0
    out = pd.DataFrame(index=wide.index)
    out["total"] = wide["total"]
    out["hydro"] = wide["hydro"]
    out["wind_solar"] = wide["new_renewable"]
    out["other"] = out["total"] - out["hydro"] - out["wind_solar"]
    return out.loc[[f for f in FYS if f in out.index]]


def revisions(rows):
    tot = rows[rows["item"] == "total"]
    multi = tot.groupby("fy").filter(lambda g: g["report_fy"].nunique() > 1)
    if multi.empty:
        return pd.DataFrame()
    return multi.pivot_table(index="fy", columns="report_fy", values="gwh")


def plot(comp):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    tot = comp[comp["category"] == "total"].set_index("fy")
    x = range(len(tot))
    axes[0].bar([i - 0.2 for i in x], tot["eehc_twh"], width=0.4, label="EEHC annual reports")
    axes[0].bar([i + 0.2 for i in x], tot["ember_twh"], width=0.4, label="Ember monthly data, summed July to June")
    axes[0].set_xticks(list(x), tot.index)
    axes[0].set_ylim(0, tot[["eehc_twh", "ember_twh"]].to_numpy().max() * 1.15)
    axes[0].set_ylabel("Total generation (TWh)")
    axes[0].set_title("(a) Total generation, Egypt")
    axes[0].legend(fontsize=8, loc="upper left")
    for cat, label in [("total", "Total"), ("hydro", "Hydro"), ("wind_solar", "Wind and solar"), ("other", "Other (mostly fossil)")]:
        s = comp[comp["category"] == cat].set_index("fy")["diff_pct"]
        axes[1].plot(s.index, s.values, marker="o", label=label)
    axes[1].axhline(0, color="grey", lw=0.8)
    axes[1].set_ylabel("Ember minus EEHC (% of EEHC)")
    axes[1].set_title("(b) Difference by category")
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "ember_vs_eehc.png", dpi=200)


def main():
    OUT.mkdir(exist_ok=True)
    rows = pd.read_csv(EEHC_CSV, dtype={"value_as_printed": str})
    problems, n_text, n_scan = check_eehc(rows)
    if problems:
        sys.exit("EEHC transcription check failed:\n" + "\n".join(problems))
    print(f"EEHC check passed: {n_text} values found on their text pages, "
          f"{n_scan} values from scanned pages, all components add up to their totals")
    ember = ember_by_fy()
    eehc = eehc_by_fy(rows)
    records = []
    for fy in eehc.index:
        for cat in CATEGORIES:
            e, h = ember.loc[fy, cat], eehc.loc[fy, cat]
            records.append({"fy": fy, "category": cat, "ember_twh": round(e, 2), "eehc_twh": round(h, 3),
                            "diff_twh": round(e - h, 2), "diff_pct": round(100 * (e - h) / h, 1)})
    comp = pd.DataFrame(records)
    comp.to_csv(OUT / "comparison.csv", index=False)
    rev = revisions(rows)
    if not rev.empty:
        rev.to_csv(OUT / "eehc_revisions.csv")
    plot(comp)
    print(comp.pivot_table(index="fy", columns="category", values="diff_pct")[CATEGORIES].to_string())
    if not rev.empty:
        print("\nEEHC totals for the same year in different reports (GWh):")
        print(rev.to_string())


if __name__ == "__main__":
    main()
