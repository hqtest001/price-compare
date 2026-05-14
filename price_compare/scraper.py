import random
import hashlib
import time
from typing import Optional


PLATFORM_CONFIG = {
    "jd": {
        "name": "京东",
        "base_url": "https://search.jd.com/Search?keyword={keyword}&enc=utf-8",
        "product_url": "https://item.jd.com/{id}.html",
        "color": "#e4393c",
        "price_range": (0.9, 1.15),
        "sales_range": (500, 80000),
        "rating_range": (4.5, 4.9),
    },
    "taobao": {
        "name": "淘宝",
        "base_url": "https://s.taobao.com/search?q={keyword}",
        "product_url": "https://detail.tmall.com/item.htm?id={id}",
        "color": "#ff5000",
        "price_range": (0.75, 1.05),
        "sales_range": (1000, 150000),
        "rating_range": (4.3, 4.9),
    },
    "pinduoduo": {
        "name": "拼多多",
        "base_url": "https://mobile.yangkeduo.com/search_result.html?search_key={keyword}",
        "product_url": "https://mobile.yangkeduo.com/goods.html?goods_id={id}",
        "color": "#e02e24",
        "price_range": (0.55, 0.90),
        "sales_range": (2000, 200000),
        "rating_range": (4.0, 4.8),
    },
}

SHOP_PREFIXES = {
    "jd": ["京东自营", "官方旗舰店", "授权专营店", "数码旗舰店", "家电专营店"],
    "taobao": ["天猫旗舰店", "品牌直营店", "淘宝金牌店", "企业店铺", "品牌专卖店"],
    "pinduoduo": ["品牌旗舰店", "百亿补贴店", "官方直营", "正品保障店", "万人团店"],
}

PRODUCT_TEMPLATES = {
    "机械键盘": {
        "base_price": 299,
        "brands": ["罗技", "雷蛇", "樱桃", "达尔优", "黑峡谷", "Keychron", "阿米洛", "IKBC", "腹灵", "杜伽"],
        "suffixes": [
            "机械键盘 青轴 RGB背光 87键",
            "机械键盘 茶轴 无线双模 全键热插拔",
            "机械键盘 红轴 Gasket结构 三模连接",
            "机械键盘 银轴 PBT键帽 全键无冲",
            "机械键盘 静音轴 便携紧凑 68键",
            "机械键盘 光轴 游戏电竞 104键",
            "机械键盘 矮轴 超薄机身 多设备切换",
            "机械键盘 复古圆键帽 蓝牙5.0 办公首选",
        ],
    },
    "iPhone": {
        "base_price": 5499,
        "brands": ["Apple", "苹果授权", "移动旗舰店", "联通旗舰店", "电信旗舰店"],
        "suffixes": [
            "iPhone 15 128GB 全网通5G",
            "iPhone 15 Pro 256GB 钛金属",
            "iPhone 15 Pro Max 512GB 原色钛金属",
            "iPhone 14 128GB 全网通5G",
            "iPhone 14 Pro 256GB 暗紫色",
            "iPhone 13 128GB 星光色",
        ],
    },
    "空气炸锅": {
        "base_price": 199,
        "brands": ["美的", "九阳", "苏泊尔", "飞利浦", "小熊", "利仁", "山本", "奥克斯"],
        "suffixes": [
            "空气炸锅 4.5L大容量 无油低脂",
            "空气炸锅 5.5L 可视窗口 智能预约",
            "空气炸锅 3.5L 迷你家用 触控面板",
            "空气炸锅 6L 复合加热 烘焙一体",
            "空气炸锅 4L 旋钮操控 经典款",
        ],
    },
    "蓝牙耳机": {
        "base_price": 199,
        "brands": ["索尼", "苹果", "华为", "小米", "漫步者", "JBL", "BOSE", "万魔", "OPPO"],
        "suffixes": [
            "蓝牙耳机 主动降噪 入耳式",
            "蓝牙耳机 半入耳 超长续航",
            "蓝牙耳机 头戴式 Hi-Res音质",
            "蓝牙耳机 骨传导 运动防水",
            "蓝牙耳机 开放式 不入耳 舒适佩戴",
            "蓝牙耳机 游戏低延迟 电竞专用",
        ],
    },
    "笔记本电脑": {
        "base_price": 4599,
        "brands": ["联想", "华为", "小米", "戴尔", "惠普", "华硕", "ThinkPad", "荣耀"],
        "suffixes": [
            "笔记本电脑 14英寸 i7-13700H 16G 512G",
            "笔记本电脑 15.6英寸 R7-7840H 16G 1T",
            "笔记本电脑 13.3英寸 轻薄本 i5 16G 512G",
            "笔记本电脑 16英寸 游戏本 RTX4060 16G 1T",
            "笔记本电脑 14英寸 商务办公 长续航",
        ],
    },
}

DEFAULT_TEMPLATE = {
    "base_price": 199,
    "brands": ["品牌A", "品牌B", "品牌C", "品牌D", "品牌E"],
    "suffixes": [
        " 高配版 旗舰款",
        " 标准版 性价比之选",
        " 入门款 基础配置",
        " 升级版 全新升级",
        " 经典款 畅销热卖",
    ],
}


def _generate_product_id(keyword: str, platform: str, index: int) -> str:
    raw = f"{keyword}_{platform}_{index}_{time.time()}"
    return hashlib.md5(raw.encode()).hexdigest()[:12]


def _generate_products_for_platform(
    keyword: str, platform: str, count: int = 8
) -> list[dict]:
    config = PLATFORM_CONFIG[platform]
    template = PRODUCT_TEMPLATES.get(keyword, DEFAULT_TEMPLATE)

    base_price = template["base_price"]
    price_low, price_high = config["price_range"]
    sales_low, sales_high = config["sales_range"]
    rating_low, rating_high = config["rating_range"]

    products = []
    for i in range(count):
        brand = random.choice(template["brands"])
        suffix = random.choice(template["suffixes"])
        name = f"{brand} {keyword} {suffix}"

        price_factor = random.uniform(price_low, price_high)
        price = round(base_price * price_factor, 2)
        original_price = round(price * random.uniform(1.05, 1.35), 2)

        sales = random.randint(sales_low, sales_high)
        shop_rating = round(random.uniform(rating_low, rating_high), 1)

        shop_prefix = random.choice(SHOP_PREFIXES[platform])
        shop_name = f"{brand}{shop_prefix}"

        product_id = _generate_product_id(keyword, platform, i)

        products.append(
            {
                "id": product_id,
                "name": name,
                "price": price,
                "original_price": original_price,
                "sales": sales,
                "shop_name": shop_name,
                "shop_rating": shop_rating,
                "platform": platform,
                "platform_name": config["name"],
                "url": config["product_url"].format(id=product_id),
                "keyword": keyword,
            }
        )

    return products


def scrape_products(
    keyword: str,
    platforms: Optional[list[str]] = None,
    count_per_platform: int = 8,
) -> list[dict]:
    if platforms is None:
        platforms = list(PLATFORM_CONFIG.keys())

    all_products = []
    for platform in platforms:
        if platform not in PLATFORM_CONFIG:
            continue
        products = _generate_products_for_platform(keyword, platform, count_per_platform)
        all_products.extend(products)

    return all_products


def get_demo_data() -> dict:
    keyword = "机械键盘"
    products = scrape_products(keyword, count_per_platform=6)
    return {
        "keyword": keyword,
        "products": products,
    }
