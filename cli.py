#!/usr/bin/env python3
import argparse
import json
import csv
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from price_compare.scraper import scrape_products
from price_compare.processor import process_products
from price_compare.visualizer import generate_charts


PLATFORM_CHOICES = ["jd", "taobao", "pinduoduo"]


def format_price(price: float) -> str:
    return f"¥{price:,.2f}"


def format_sales(sales: int) -> str:
    if sales >= 10000:
        return f"{sales / 10000:.1f}万"
    return f"{sales:,}"


def print_results(result: dict, keyword: str):
    stats = result["stats"]
    products = result["products"]
    recommendations = result["recommendations"]

    print("\n" + "=" * 80)
    print(f"  🔍 搜索关键词: {keyword}")
    print(f"  📊 采集商品数: {stats['count']} | 最低价: {format_price(stats['min_price'])} | "
          f"最高价: {format_price(stats['max_price'])} | 均价: {format_price(stats['avg_price'])}")
    print("=" * 80)

    print(f"\n{'序号':<4} {'平台':<6} {'商品名称':<35} {'价格':<12} {'原价':<12} "
          f"{'销量':<10} {'店铺评分':<8} {'性价比':<8} {'标签'}")
    print("-" * 120)

    for i, p in enumerate(products, 1):
        tags_str = " | ".join(p.get("tags", []))
        print(
            f"{i:<4} {p['platform_name']:<6} {p['name'][:33]:<35} "
            f"{format_price(p['price']):<12} {format_price(p['original_price']):<12} "
            f"{format_sales(p['sales']):<10} {p['shop_rating']:<8} "
            f"{p['value_score']:<8} {tags_str}"
        )

    if recommendations:
        print("\n" + "=" * 80)
        print("  🏆 性价比推荐")
        print("=" * 80)
        for rec in recommendations:
            type_label = {
                "best_value": "⭐ 最佳性价比",
                "lowest_price": "💰 最低价",
                "highest_rating": "🌟 最高评分",
            }.get(rec["type"], "📌 推荐")
            print(f"\n  {type_label}")
            print(f"    商品: {rec['product_name']}")
            print(f"    价格: {format_price(rec['product_price'])}")
            print(f"    理由: {rec['reason']}")

    print()


def save_json(result: dict, keyword: str, output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, f"{keyword}_result.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"📄 JSON结果已保存: {filepath}")


def save_csv(products: list, keyword: str, output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, f"{keyword}_result.csv")
    if not products:
        return
    fieldnames = ["id", "name", "price", "original_price", "sales", "shop_name",
                  "shop_rating", "platform", "platform_name", "url", "value_score", "tags"]
    with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for p in products:
            row = {k: p.get(k, "") for k in fieldnames}
            row["tags"] = "|".join(row["tags"]) if isinstance(row["tags"], list) else row["tags"]
            writer.writerow(row)
    print(f"📊 CSV结果已保存: {filepath}")


def main():
    parser = argparse.ArgumentParser(
        description="电商商品价格自动化采集与对比工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python cli.py search 机械键盘
  python cli.py search iPhone --platforms jd taobao
  python cli.py search 蓝牙耳机 --output result --charts
  python cli.py demo
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    search_parser = subparsers.add_parser("search", help="搜索采集商品")
    search_parser.add_argument("keyword", help="搜索关键词")
    search_parser.add_argument(
        "--platforms",
        nargs="+",
        choices=PLATFORM_CHOICES,
        default=PLATFORM_CHOICES,
        help="采集平台 (默认: 全部)",
    )
    search_parser.add_argument(
        "--count",
        type=int,
        default=8,
        help="每个平台采集数量 (默认: 8)",
    )
    search_parser.add_argument(
        "--output",
        default="output",
        help="输出目录 (默认: output)",
    )
    search_parser.add_argument(
        "--charts",
        action="store_true",
        help="生成价格对比图表",
    )
    search_parser.add_argument(
        "--json",
        action="store_true",
        help="保存JSON结果文件",
    )
    search_parser.add_argument(
        "--csv",
        action="store_true",
        help="保存CSV结果文件",
    )

    demo_parser = subparsers.add_parser("demo", help="运行示例数据演示")
    demo_parser.add_argument(
        "--output",
        default="output",
        help="输出目录 (默认: output)",
    )
    demo_parser.add_argument(
        "--charts",
        action="store_true",
        help="生成价格对比图表",
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "demo":
        print("🚀 运行示例数据演示 (关键词: 机械键盘)...")
        from price_compare.scraper import get_demo_data
        demo = get_demo_data()
        products = demo["products"]
        keyword = demo["keyword"]
    elif args.command == "search":
        keyword = args.keyword
        print(f"🔍 正在采集 [{keyword}] 的商品信息...")
        print(f"   平台: {', '.join(args.platforms)}")
        products = scrape_products(keyword, args.platforms, args.count)
    else:
        parser.print_help()
        sys.exit(1)

    result = process_products(products)
    result["keyword"] = keyword

    print_results(result, keyword)

    output_dir = args.output

    if args.command == "search" and args.json:
        save_json(result, keyword, output_dir)

    if args.command == "search" and args.csv:
        save_csv(result["products"], keyword, output_dir)

    if args.charts:
        chart_files = generate_charts(result["products"], output_dir)
        if chart_files:
            print("\n📈 图表已生成:")
            for name, path in chart_files.items():
                print(f"   {name}: {path}")

    if args.command == "demo":
        save_json(result, keyword, output_dir)
        save_csv(result["products"], keyword, output_dir)
        chart_files = generate_charts(result["products"], output_dir)
        if chart_files:
            print("\n📈 图表已生成:")
            for name, path in chart_files.items():
                print(f"   {name}: {path}")


if __name__ == "__main__":
    main()
