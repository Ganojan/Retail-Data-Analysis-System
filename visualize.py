"""
visualize.py
Generates analysis charts using Matplotlib and Seaborn.
All figures are saved to ./charts/
"""

import os
import warnings
import matplotlib
matplotlib.use("Agg")                        # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import pandas as pd
import numpy as np

import queries

warnings.filterwarnings("ignore")

CHARTS_DIR = "charts"
os.makedirs(CHARTS_DIR, exist_ok=True)

# Theme ---------------------------------------------------------------------
PALETTE   = ["#2563EB", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#06B6D4"]
BG        = "#0F172A"
CARD      = "#1E293B"
TEXT      = "#F1F5F9"
SUBTEXT   = "#94A3B8"
ACCENT    = "#2563EB"

sns.set_theme(style="darkgrid", palette=PALETTE)

def _save(fig, name):
    path = os.path.join(CHARTS_DIR, name)
    fig.savefig(path, dpi=140, bbox_inches="tight",
                facecolor=BG, edgecolor="none")
    plt.close(fig)
    print(f"  Saved: {path}")
    return path


def _fig(w=12, h=5):
    fig, ax = plt.subplots(figsize=(w, h), facecolor=BG)
    ax.set_facecolor(CARD)
    for spine in ax.spines.values():
        spine.set_edgecolor("#334155")
    ax.tick_params(colors=SUBTEXT, labelsize=9)
    ax.xaxis.label.set_color(SUBTEXT)
    ax.yaxis.label.set_color(SUBTEXT)
    return fig, ax


def _title(ax, t, sub=None):
    ax.set_title(t, color=TEXT, fontsize=13, fontweight="bold", pad=12)
    if sub:
        ax.annotate(sub, xy=(0.5, 1.01), xycoords="axes fraction",
                    ha="center", color=SUBTEXT, fontsize=9)


# 1. Monthly Revenue --------------------------------------------------------

def plot_monthly_revenue():
    df = queries.monthly_revenue()
    df["month"] = pd.to_datetime(df["month"])

    fig, ax = _fig(14, 5)
    ax.fill_between(df["month"], df["total_revenue"], alpha=0.18, color=ACCENT)
    ax.plot(df["month"], df["total_revenue"], color=ACCENT, linewidth=2.5,
            marker="o", markersize=4, zorder=5)

    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"${v:,.0f}"))
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (CAD)")
    _title(ax, "Monthly Revenue", "Completed orders only")
    fig.tight_layout()
    return _save(fig, "01_monthly_revenue.png")


# 2. Revenue by Category (bar) ----------------------------------------------

def plot_category_revenue():
    df = queries.revenue_by_category().sort_values("revenue")

    fig, ax = _fig(10, 5)
    bars = ax.barh(df["category"], df["revenue"],
                   color=PALETTE[:len(df)], edgecolor="none", height=0.55)

    for bar, val in zip(bars, df["revenue"]):
        ax.text(val + 500, bar.get_y() + bar.get_height() / 2,
                f"${val:,.0f}", va="center", color=TEXT, fontsize=8)

    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1e3:.0f}K"))
    ax.set_xlabel("Revenue (CAD)")
    _title(ax, "Revenue by Product Category")
    fig.tight_layout()
    return _save(fig, "02_revenue_by_category.png")


# 3. Top 10 Products --------------------------------------------------------

def plot_top_products():
    df = queries.top_products(10).sort_values("revenue")

    fig, ax = _fig(11, 6)
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(df))]
    ax.barh(df["product_name"], df["revenue"], color=colors,
            edgecolor="none", height=0.6)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1e3:.0f}K"))
    ax.set_xlabel("Revenue (CAD)")
    _title(ax, "Top 10 Products by Revenue")
    fig.tight_layout()
    return _save(fig, "03_top_products.png")


# 4. Order Status Pie -------------------------------------------------------

def plot_order_status():
    df = queries.order_status_summary()

    fig, ax = plt.subplots(figsize=(7, 5), facecolor=BG)
    wedge_colors = [ACCENT, "#EF4444", "#F59E0B"]
    wedges, texts, autotexts = ax.pie(
        df["orders"], labels=df["status"], autopct="%1.1f%%",
        colors=wedge_colors[:len(df)], startangle=140,
        wedgeprops=dict(edgecolor=BG, linewidth=2),
        textprops=dict(color=TEXT, fontsize=10),
    )
    for at in autotexts:
        at.set_color(BG)
        at.set_fontweight("bold")
    ax.set_title("Order Status Distribution", color=TEXT, fontsize=13,
                 fontweight="bold")
    return _save(fig, "04_order_status.png")


# 5. Rating Distribution ----------------------------------------------------

def plot_rating_distribution():
    df = queries.rating_distribution()

    fig, ax = _fig(8, 4)
    star_colors = ["#EF4444", "#F97316", "#F59E0B", "#84CC16", "#10B981"]
    bars = ax.bar(df["rating"].astype(str), df["count"],
                  color=star_colors, edgecolor="none", width=0.55)
    for bar, val in zip(bars, df["count"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                str(val), ha="center", color=TEXT, fontsize=9)
    ax.set_xlabel("Star Rating")
    ax.set_ylabel("Number of Reviews")
    _title(ax, "Rating Distribution")
    fig.tight_layout()
    return _save(fig, "05_rating_distribution.png")


# 6. Avg Rating by Category (horizontal) -----------------------------------

def plot_avg_rating_by_category():
    df = queries.avg_rating_by_category().sort_values("avg_rating")

    fig, ax = _fig(10, 5)
    bars = ax.barh(df["category"], df["avg_rating"],
                   color=PALETTE[:len(df)], edgecolor="none", height=0.55)
    for bar, val in zip(bars, df["avg_rating"]):
        ax.text(val + 0.02, bar.get_y() + bar.get_height() / 2,
                f"★ {val:.2f}", va="center", color=TEXT, fontsize=9)
    ax.set_xlim(0, 5.3)
    ax.set_xlabel("Average Rating (out of 5)")
    _title(ax, "Average Product Rating by Category")
    fig.tight_layout()
    return _save(fig, "06_avg_rating_by_category.png")


# 7. Age Segment Revenue ----------------------------------------------------

def plot_age_segment_revenue():
    df = queries.customer_age_segments()

    fig, ax = _fig(9, 4)
    x = np.arange(len(df))
    ax.bar(x, df["revenue"], color=PALETTE[:len(df)],
           edgecolor="none", width=0.55)
    ax.set_xticks(x)
    ax.set_xticklabels(df["age_group"], color=TEXT)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v/1e3:.0f}K"))
    ax.set_ylabel("Revenue (CAD)")
    _title(ax, "Revenue by Customer Age Group")
    fig.tight_layout()
    return _save(fig, "07_age_segment_revenue.png")


# 8. Province Revenue Heatmap -----------------------------------------------

def plot_province_heatmap():
    df = queries.revenue_by_province()

    fig, ax = _fig(8, 4)
    pivot = df.set_index("province")[["revenue"]]
    sns.heatmap(pivot, annot=True, fmt=",.0f", cmap="Blues",
                linewidths=0.4, linecolor="#0F172A", ax=ax,
                annot_kws={"size": 9, "color": BG})
    ax.set_ylabel("")
    _title(ax, "Revenue by Province (CAD)")
    fig.tight_layout()
    return _save(fig, "08_province_heatmap.png")


# 9. Monthly Orders vs Revenue (dual-axis) ----------------------------------

def plot_dual_axis():
    df = queries.monthly_revenue()
    df["month"] = pd.to_datetime(df["month"])

    fig, ax1 = plt.subplots(figsize=(14, 5), facecolor=BG)
    ax1.set_facecolor(CARD)
    for spine in ax1.spines.values():
        spine.set_edgecolor("#334155")

    color1, color2 = "#2563EB", "#10B981"

    ax1.bar(df["month"], df["total_revenue"], width=20,
            color=color1, alpha=0.55, label="Revenue")
    ax1.set_ylabel("Revenue (CAD)", color=color1)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    ax1.tick_params(axis="y", colors=color1)
    ax1.tick_params(axis="x", colors=SUBTEXT)

    ax2 = ax1.twinx()
    ax2.set_facecolor("none")
    ax2.plot(df["month"], df["orders"], color=color2, linewidth=2.5,
             marker="o", markersize=4, label="Orders")
    ax2.set_ylabel("Number of Orders", color=color2)
    ax2.tick_params(axis="y", colors=color2)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2,
               facecolor=CARD, labelcolor=TEXT, fontsize=9, loc="upper left")

    ax1.set_title("Monthly Revenue vs Orders", color=TEXT,
                  fontsize=13, fontweight="bold", pad=12)
    fig.tight_layout()
    return _save(fig, "09_revenue_vs_orders.png")


# Main ----------------------------------------------------------------------

if __name__ == "__main__":
    print("\nGenerating charts ...\n")
    plot_monthly_revenue()
    plot_category_revenue()
    plot_top_products()
    plot_order_status()
    plot_rating_distribution()
    plot_avg_rating_by_category()
    plot_age_segment_revenue()
    plot_province_heatmap()
    plot_dual_axis()
    print(f"\nAll charts saved to ./{CHARTS_DIR}/\n")
