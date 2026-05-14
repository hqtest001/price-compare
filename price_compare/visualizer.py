import os
from collections import defaultdict


def generate_charts(products: list[dict], output_dir: str = "output") -> dict:
    os.makedirs(output_dir, exist_ok=True)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.rcParams["font.sans-serif"] = ["Noto Sans CJK JP", "Noto Sans CJK SC", "WenQuanYi Micro Hei", "SimHei", "DejaVu Sans"]
        plt.rcParams["axes.unicode_minus"] = False
        _has_matplotlib = True
    except ImportError:
        _has_matplotlib = False

    chart_files = {}

    if not products or not _has_matplotlib:
        return chart_files

    platform_colors = {
        "jd": "#e4393c",
        "taobao": "#ff5000",
        "pinduoduo": "#e02e24",
    }

    price_chart_path = os.path.join(output_dir, "price_comparison.png")
    fig, ax = plt.subplots(figsize=(14, 7))

    platform_groups = defaultdict(list)
    for p in products:
        platform_groups[p["platform"]].append(p)

    x_positions = []
    x_labels = []
    bar_colors = []
    bar_values = []
    pos = 0

    for platform, group in platform_groups.items():
        for p in group:
            x_positions.append(pos)
            x_labels.append(p["name"][:15] + "..." if len(p["name"]) > 15 else p["name"])
            bar_colors.append(platform_colors.get(platform, "#999999"))
            bar_values.append(p["price"])
            pos += 1
        pos += 1

    bars = ax.bar(x_positions, bar_values, color=bar_colors, width=0.7, edgecolor="white", linewidth=0.5)

    for bar, val in zip(bars, bar_values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(bar_values) * 0.01,
            f"¥{val:.0f}",
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold",
        )

    ax.set_xticks(x_positions)
    ax.set_xticklabels(x_labels, rotation=45, ha="right", fontsize=7)
    ax.set_ylabel("价格 (¥)")
    ax.set_title("各平台商品价格对比", fontsize=14, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=platform_colors[p], label=n)
        for p, n in [("jd", "京东"), ("taobao", "淘宝"), ("pinduoduo", "拼多多")]
        if p in platform_groups
    ]
    ax.legend(handles=legend_elements, loc="upper right")

    plt.tight_layout()
    plt.savefig(price_chart_path, dpi=150, bbox_inches="tight")
    plt.close()
    chart_files["price_comparison"] = price_chart_path

    radar_chart_path = os.path.join(output_dir, "value_radar.png")
    top_products = sorted(products, key=lambda p: p["value_score"], reverse=True)[:5]

    if len(top_products) >= 2:
        import numpy as np

        categories = ["价格优势", "销量表现", "店铺评分", "折扣力度", "综合性价比"]
        num_cats = len(categories)
        angles = np.linspace(0, 2 * np.pi, num_cats, endpoint=False).tolist()
        angles += angles[:1]

        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))

        for p in top_products:
            prices = [pp["price"] for pp in products]
            max_p, min_p = max(prices), min(prices)
            price_adv = ((max_p - p["price"]) / (max_p - min_p) * 100) if max_p > min_p else 50

            sales_list = [pp["sales"] for pp in products]
            max_s, min_s = max(sales_list), min(sales_list)
            sales_perf = ((p["sales"] - min_s) / (max_s - min_s) * 100) if max_s > min_s else 50

            shop_score = p["shop_rating"] / 5.0 * 100

            discount = (
                (p["original_price"] - p["price"]) / p["original_price"] * 100
                if p["original_price"] > p["price"]
                else 0
            )

            values = [price_adv, sales_perf, shop_score, discount, p["value_score"]]
            values += values[:1]

            color = platform_colors.get(p["platform"], "#999999")
            ax.plot(angles, values, "o-", linewidth=2, label=p["name"][:12], color=color, markersize=4)
            ax.fill(angles, values, alpha=0.1, color=color)

        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, fontsize=10)
        ax.set_ylim(0, 100)
        ax.set_title("Top 5 商品综合评分雷达图", fontsize=14, fontweight="bold", pad=20)
        ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=8)

        plt.tight_layout()
        plt.savefig(radar_chart_path, dpi=150, bbox_inches="tight")
        plt.close()
        chart_files["value_radar"] = radar_chart_path

    return chart_files
