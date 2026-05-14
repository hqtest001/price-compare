from typing import Optional


def clean_products(products: list[dict]) -> list[dict]:
    seen = set()
    cleaned = []
    for p in products:
        key = (p["name"], p["platform"])
        if key in seen:
            continue
        seen.add(key)

        if p["price"] <= 0:
            continue
        if not p.get("name") or len(p["name"].strip()) == 0:
            continue

        p["price"] = round(float(p["price"]), 2)
        p["original_price"] = round(float(p.get("original_price", p["price"])), 2)
        p["sales"] = max(0, int(p.get("sales", 0)))
        p["shop_rating"] = min(5.0, max(0.0, float(p.get("shop_rating", 0.0))))

        cleaned.append(p)

    return cleaned


def calculate_value_scores(products: list[dict]) -> list[dict]:
    if not products:
        return products

    prices = [p["price"] for p in products]
    sales_list = [p["sales"] for p in products]
    ratings = [p["shop_rating"] for p in products]

    min_price, max_price = min(prices), max(prices)
    min_sales, max_sales = min(sales_list), max(sales_list)

    for p in products:
        if max_price > min_price:
            price_score = ((max_price - p["price"]) / (max_price - min_price)) * 100
        else:
            price_score = 50.0

        if max_sales > min_sales:
            sales_score = ((p["sales"] - min_sales) / (max_sales - min_sales)) * 100
        else:
            sales_score = 50.0

        shop_rating_score = (p["shop_rating"] / 5.0) * 100

        if p["original_price"] > p["price"]:
            discount_score = (
                (p["original_price"] - p["price"]) / p["original_price"]
            ) * 100
        else:
            discount_score = 0.0

        p["value_score"] = round(
            price_score * 0.4
            + sales_score * 0.25
            + shop_rating_score * 0.25
            + discount_score * 0.1,
            1,
        )

    return products


def sort_by_price(products: list[dict], ascending: bool = True) -> list[dict]:
    return sorted(products, key=lambda p: p["price"], reverse=not ascending)


def generate_stats(products: list[dict]) -> dict:
    if not products:
        return {
            "min_price": 0,
            "max_price": 0,
            "avg_price": 0,
            "count": 0,
        }

    prices = [p["price"] for p in products]
    return {
        "min_price": round(min(prices), 2),
        "max_price": round(max(prices), 2),
        "avg_price": round(sum(prices) / len(prices), 2),
        "count": len(products),
    }


def generate_recommendations(products: list[dict]) -> list[dict]:
    if not products:
        return []

    recommendations = []

    best_value = max(products, key=lambda p: p["value_score"])
    recommendations.append(
        {
            "product_id": best_value["id"],
            "product_name": best_value["name"],
            "product_price": best_value["price"],
            "reason": f"综合性价比最高（评分 {best_value['value_score']}），价格 ¥{best_value['price']}，销量 {best_value['sales']:,}，店铺评分 {best_value['shop_rating']}",
            "type": "best_value",
        }
    )

    lowest = min(products, key=lambda p: p["price"])
    if lowest["id"] != best_value["id"]:
        recommendations.append(
            {
                "product_id": lowest["id"],
                "product_name": lowest["name"],
                "product_price": lowest["price"],
                "reason": f"全网最低价 ¥{lowest['price']}，来自{lowest['platform_name']}",
                "type": "lowest_price",
            }
        )

    highest_rated = max(products, key=lambda p: p["shop_rating"])
    if highest_rated["id"] not in {best_value["id"], lowest["id"]}:
        recommendations.append(
            {
                "product_id": highest_rated["id"],
                "product_name": highest_rated["name"],
                "product_price": highest_rated["price"],
                "reason": f"店铺评分最高 {highest_rated['shop_rating']}，品质保障",
                "type": "highest_rating",
            }
        )

    return recommendations


def generate_tags(products: list[dict]) -> list[dict]:
    if not products:
        return products

    best_value = max(products, key=lambda p: p["value_score"])
    lowest = min(products, key=lambda p: p["price"])
    highest_rated = max(products, key=lambda p: p["shop_rating"])
    highest_sales = max(products, key=lambda p: p["sales"])

    platform_best = {}
    for p in products:
        plat = p["platform"]
        if plat not in platform_best or p["price"] < platform_best[plat]["price"]:
            platform_best[plat] = p

    for p in products:
        tags = []

        if p["id"] == best_value["id"]:
            tags.append("最佳性价比")
        if p["id"] == lowest["id"]:
            tags.append("最低价")
        if p["id"] == highest_rated["id"]:
            tags.append("最高评分")
        if p["id"] == highest_sales["id"]:
            tags.append("销量冠军")

        if p["id"] in {v["id"] for v in platform_best.values()}:
            plat_name = p["platform_name"]
            tags.append(f"{plat_name}最低价")

        discount = (
            (p["original_price"] - p["price"]) / p["original_price"] * 100
            if p["original_price"] > p["price"]
            else 0
        )
        if discount >= 20:
            tags.append(f"大促折扣{discount:.0f}%")

        p["tags"] = tags

    return products


def process_products(
    products: list[dict],
    sort_ascending: bool = True,
) -> dict:
    cleaned = clean_products(products)
    scored = calculate_value_scores(cleaned)
    tagged = generate_tags(scored)
    sorted_products = sort_by_price(tagged, ascending=sort_ascending)
    stats = generate_stats(sorted_products)
    recommendations = generate_recommendations(sorted_products)

    return {
        "products": sorted_products,
        "stats": stats,
        "recommendations": recommendations,
    }
