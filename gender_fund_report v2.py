#!/usr/bin/env python3
from __future__ import annotations

import math
import os
from pathlib import Path

ROOT = Path.cwd()
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mplconfig"))
os.environ.setdefault("XDG_CACHE_HOME", str(ROOT / ".cache"))
Path(os.environ["MPLCONFIGDIR"]).mkdir(parents=True, exist_ok=True)
Path(os.environ["XDG_CACHE_HOME"]).mkdir(parents=True, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from openpyxl import load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill


INPUT_FILE = "Funds database exercise_gender copy.xlsx"
OUTPUT_XLSX = "Funds database_gender_ranked_report.xlsx"
OUTPUT_PDF = "Funds database_gender_ranked_report.pdf"
SOURCE_SHEET = "Sheet1"


def safe_ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    num = pd.to_numeric(numerator, errors="coerce")
    den = pd.to_numeric(denominator, errors="coerce")
    ratio = num / den.replace({0: np.nan})
    return ratio.clip(lower=0, upper=1)


def build_ranked_funds(df: pd.DataFrame) -> pd.DataFrame:
    ranked = df.copy()
    ranked.columns = [str(c) for c in ranked.columns]

    ranked["female_employee_ratio"] = safe_ratio(
        ranked["n_female_employees"], ranked["n_employees"]
    )
    ranked["female_investment_ratio"] = safe_ratio(
        ranked["n_female_investment_prof"], ranked["n_investment_profs"]
    )
    ranked["female_partner_ratio"] = safe_ratio(
        ranked["n_female_partners"], ranked["n_partners"]
    )
    ranked["female_ic_ratio"] = safe_ratio(
        ranked["n_female_ic"], ranked["n_ic"]
    )
    ranked["managing_partner_woman_flag"] = ranked["yn_managing_partner_woman"].map(
        {"Yes": 1.0, "No": 0.0}
    )

    indicator_cols = [
        "female_employee_ratio",
        "female_investment_ratio",
        "female_partner_ratio",
        "female_ic_ratio",
        "managing_partner_woman_flag",
    ]
    ranked["gender_index"] = ranked[indicator_cols].mean(axis=1, skipna=True) * 100
    ranked["gender_index"] = ranked["gender_index"].round(2)
    ranked["rank"] = ranked["gender_index"].rank(method="dense", ascending=False)
    ranked.sort_values(
        by=["gender_index", "female_partner_ratio", "female_investment_ratio", "Fund ID"],
        ascending=[False, False, False, True],
        inplace=True,
    )
    ranked["rank"] = range(1, len(ranked) + 1)
    return ranked


def build_top5_vs_rest(ranked: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    top5 = ranked.head(5).copy()
    rest = ranked.iloc[5:].copy()

    metrics = [
        ("gender_index", "Gender index"),
        ("female_employee_ratio", "Female employee ratio"),
        ("female_investment_ratio", "Female investment ratio"),
        ("female_partner_ratio", "Female partner ratio"),
        ("female_ic_ratio", "Female IC ratio"),
        ("managing_partner_woman_flag", "Managing partner woman flag"),
        ("fund size (USD)", "Fund size (USD)"),
        ("Vintage", "Vintage"),
    ]

    rows: list[dict[str, float | str]] = []
    for column, label in metrics:
        top_mean = pd.to_numeric(top5[column], errors="coerce").mean()
        rest_mean = pd.to_numeric(rest[column], errors="coerce").mean()
        delta = top_mean - rest_mean
        if "ratio" in column or column in {"managing_partner_woman_flag"}:
            scale = 100
            top_mean *= scale
            rest_mean *= scale
            delta *= scale
        rows.append(
            {
                "metric": label,
                "top_5_average": round(float(top_mean), 2) if not math.isnan(top_mean) else np.nan,
                "rest_average": round(float(rest_mean), 2) if not math.isnan(rest_mean) else np.nan,
                "delta_top5_minus_rest": round(float(delta), 2) if not math.isnan(delta) else np.nan,
            }
        )

    comparison = pd.DataFrame(rows)
    top5_export = top5[
        [
            "rank",
            "Fund ID",
            "Strategy",
            "Vintage",
            "fund size (USD)",
            "gender_index",
            "female_employee_ratio",
            "female_investment_ratio",
            "female_partner_ratio",
            "female_ic_ratio",
            "managing_partner_woman_flag",
        ]
    ].copy()

    ratio_cols = [
        "female_employee_ratio",
        "female_investment_ratio",
        "female_partner_ratio",
        "female_ic_ratio",
        "managing_partner_woman_flag",
    ]
    for col in ratio_cols:
        top5_export[col] = (pd.to_numeric(top5_export[col], errors="coerce") * 100).round(2)

    return top5_export, comparison


def build_trend_table(ranked: pd.DataFrame) -> pd.DataFrame:
    top5 = ranked.head(5)
    rest = ranked.iloc[5:]
    trend_cols = [
        ("female_employee_ratio", "Female employee ratio"),
        ("female_investment_ratio", "Female investment ratio"),
        ("female_partner_ratio", "Female partner ratio"),
        ("female_ic_ratio", "Female IC ratio"),
        ("managing_partner_woman_flag", "Managing partner woman flag"),
    ]
    rows: list[dict[str, str | float]] = []
    for col, label in trend_cols:
        top_val = pd.to_numeric(top5[col], errors="coerce").mean() * 100
        rest_val = pd.to_numeric(rest[col], errors="coerce").mean() * 100
        delta = top_val - rest_val
        direction = "Higher" if delta > 0 else "Lower" if delta < 0 else "Flat"
        rows.append(
            {
                "indicator": label,
                "top_5_average_pct": round(float(top_val), 2),
                "rest_average_pct": round(float(rest_val), 2),
                "difference_pct_points": round(float(delta), 2),
                "trend_vs_rest": direction,
            }
        )
    return pd.DataFrame(rows)


def autosize_and_style(workbook_path: Path) -> None:
    wb = load_workbook(workbook_path)
    header_fill = PatternFill(fill_type="solid", fgColor="D9EAF7")
    header_font = Font(bold=True)
    for ws in wb.worksheets:
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
        for col_cells in ws.columns:
            width = max(len(str(c.value)) if c.value is not None else 0 for c in col_cells)
            ws.column_dimensions[col_cells[0].column_letter].width = min(max(width + 2, 12), 32)

    charts_ws = wb["charts"]

    rank_sheet = wb["fund_gender_ranking"]
    top5_chart = BarChart()
    top5_chart.type = "bar"
    top5_chart.style = 10
    top5_chart.title = "Top 5 Funds by Gender Index"
    top5_chart.x_axis.title = "Gender index"
    top5_chart.y_axis.title = "Fund ID"
    top5_data = Reference(rank_sheet, min_col=17, min_row=1, max_row=6)
    top5_cats = Reference(rank_sheet, min_col=2, min_row=2, max_row=6)
    top5_chart.add_data(top5_data, titles_from_data=True)
    top5_chart.set_categories(top5_cats)
    charts_ws.add_chart(top5_chart, "B3")

    comparison_sheet = wb["top5_vs_rest"]
    compare_chart = BarChart()
    compare_chart.type = "col"
    compare_chart.style = 11
    compare_chart.title = "Top 5 vs Rest: Key Gender Metrics"
    compare_chart.x_axis.title = "Metric"
    compare_chart.y_axis.title = "Percentage / Index"
    compare_data = Reference(comparison_sheet, min_col=2, min_row=1, max_col=3, max_row=6)
    compare_cats = Reference(comparison_sheet, min_col=1, min_row=2, max_row=6)
    compare_chart.add_data(compare_data, titles_from_data=True)
    compare_chart.set_categories(compare_cats)
    charts_ws.add_chart(compare_chart, "J3")

    trend_sheet = wb["trend_flags"]
    delta_chart = BarChart()
    delta_chart.type = "bar"
    delta_chart.style = 12
    delta_chart.title = "Top 5 Advantage vs Rest"
    delta_chart.x_axis.title = "Difference (percentage points)"
    delta_chart.y_axis.title = "Indicator"
    delta_data = Reference(trend_sheet, min_col=4, min_row=1, max_row=6)
    delta_cats = Reference(trend_sheet, min_col=1, min_row=2, max_row=6)
    delta_chart.add_data(delta_data, titles_from_data=True)
    delta_chart.set_categories(delta_cats)
    charts_ws.add_chart(delta_chart, "B22")

    wb.save(workbook_path)


def build_pdf_report(
    ranked: pd.DataFrame,
    comparison: pd.DataFrame,
    trend_flags: pd.DataFrame,
    output_path: Path,
) -> None:
    top5 = ranked.head(5).copy()
    rest = ranked.iloc[5:].copy()

    fig = plt.figure(figsize=(11.69, 8.27))
    fig.patch.set_facecolor("white")

    title_ax = fig.add_axes([0.05, 0.90, 0.90, 0.08])
    title_ax.axis("off")
    title_ax.text(0, 0.75, "Gender Ranking Summary Report", fontsize=20, fontweight="bold")
    title_ax.text(
        0,
        0.30,
        "Source: Sheet1 from Funds database_STC candidate exercise_gender copy.xlsx",
        fontsize=10,
        color="#555555",
    )
    title_ax.text(
        0,
        0.02,
        "Method: gender index = average of female employee, investment, partner, IC ratios and managing partner woman flag.",
        fontsize=9,
        color="#555555",
    )

    top5_ax = fig.add_axes([0.05, 0.52, 0.42, 0.30])
    y_labels = top5["Fund ID"].astype(str).tolist()[::-1]
    scores = top5["gender_index"].tolist()[::-1]
    top5_ax.barh(y_labels, scores, color="#2F6B7C")
    top5_ax.set_title("Top 5 Funds by Gender Index", fontsize=12)
    top5_ax.set_xlabel("Gender index")

    compare_ax = fig.add_axes([0.55, 0.52, 0.40, 0.30])
    compare_subset = comparison.iloc[:6].copy()
    x = np.arange(len(compare_subset))
    width = 0.35
    compare_ax.bar(x - width / 2, compare_subset["top_5_average"], width, label="Top 5", color="#7FB069")
    compare_ax.bar(x + width / 2, compare_subset["rest_average"], width, label="Rest", color="#D95D39")
    compare_ax.set_xticks(x)
    compare_ax.set_xticklabels(
        [
            "Index",
            "Emp.",
            "Inv.",
            "Partners",
            "IC",
            "MP flag",
        ],
        rotation=20,
    )
    compare_ax.set_title("Top 5 vs Rest", fontsize=12)
    compare_ax.legend(fontsize=8)

    table_ax = fig.add_axes([0.05, 0.10, 0.55, 0.30])
    table_ax.axis("off")
    table_df = top5[
        ["rank", "Fund ID", "Strategy", "gender_index", "female_partner_ratio", "female_investment_ratio"]
    ].copy()
    table_df["female_partner_ratio"] = (table_df["female_partner_ratio"] * 100).round(1)
    table_df["female_investment_ratio"] = (table_df["female_investment_ratio"] * 100).round(1)
    table = table_ax.table(
        cellText=table_df.values,
        colLabels=["Rank", "Fund ID", "Strategy", "Index", "Partner %", "Invest %"],
        loc="center",
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.4)
    table_ax.set_title("Top 5 Fund Snapshot", fontsize=12, pad=12)

    notes_ax = fig.add_axes([0.66, 0.08, 0.29, 0.30])
    notes_ax.axis("off")
    bullets = [
        f"Top 5 average gender index: {comparison.iloc[0]['top_5_average']:.2f}",
        f"Rest average gender index: {comparison.iloc[0]['rest_average']:.2f}",
        f"Top 5 average female partner ratio is {trend_flags.iloc[2]['difference_pct_points']:.1f} pts above the rest.",
        f"Top 5 average female investment ratio is {trend_flags.iloc[1]['difference_pct_points']:.1f} pts above the rest.",
        f"Managing partner woman flag is {trend_flags.iloc[4]['difference_pct_points']:.1f} pts above the rest.",
        f"Average vintage for top 5: {comparison.loc[comparison['metric'] == 'Vintage', 'top_5_average'].iloc[0]:.1f}",
        f"Average vintage for rest: {comparison.loc[comparison['metric'] == 'Vintage', 'rest_average'].iloc[0]:.1f}",
    ]
    notes_ax.text(0, 1.0, "Highlights", fontsize=12, fontweight="bold", va="top")
    notes_ax.text(0, 0.92, "\n".join(f"- {line}" for line in bullets), fontsize=10, va="top")

    with PdfPages(output_path) as pdf:
        pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    root = Path.cwd()
    input_path = root / INPUT_FILE
    output_xlsx = root / OUTPUT_XLSX
    output_pdf = root / OUTPUT_PDF

    df = pd.read_excel(input_path, sheet_name=SOURCE_SHEET)
    ranked = build_ranked_funds(df)
    top5_export, comparison = build_top5_vs_rest(ranked)
    trend_flags = build_trend_table(ranked)

    with pd.ExcelWriter(output_xlsx, engine="openpyxl") as writer:
        ranked.to_excel(writer, sheet_name="fund_gender_ranking", index=False)
        top5_export.to_excel(writer, sheet_name="top_5_funds", index=False)
        comparison.to_excel(writer, sheet_name="top5_vs_rest", index=False)
        trend_flags.to_excel(writer, sheet_name="trend_flags", index=False)
        pd.DataFrame(
            {
                "assumption": [
                    "Gender is modeled from female representation ratios and the managing partner woman flag.",
                    "Trend is interpreted as top-5 average indicator difference versus the rest of funds because the source is cross-sectional, not time-series.",
                ]
            }
        ).to_excel(writer, sheet_name="methodology", index=False)
        pd.DataFrame({"chart_sheet": ["See embedded charts in this workbook."]}).to_excel(
            writer, sheet_name="charts", index=False
        )

    autosize_and_style(output_xlsx)
    build_pdf_report(ranked, comparison, trend_flags, output_pdf)

    print(output_xlsx.name)
    print(output_pdf.name)


if __name__ == "__main__":
    main()
