# 电商商品价格自动化采集与对比工具

一款基于Python的电商商品价格采集与对比工具，支持京东、淘宝、拼多多多平台数据采集，自动清洗去重，智能性价比推荐，并提供可视化图表。

## ✨ 功能特性

- 🔍 **多平台数据采集**：支持京东、淘宝、拼多多三大主流电商平台
- 📊 **智能数据处理**：自动清洗去重、按价格排序、智能评分计算
- 🎯 **智能推荐系统**：基于算法自动标注最佳性价比、最低价、最高评分商品
- 📈 **数据可视化**：价格分布图、雷达图、横向对比表格
- 🖥️ **双端支持**：CLI命令行工具 + Web演示页面

## 🛠️ 技术栈

- **后端**：Python 3.10+, Flask, pandas
- **前端**：HTML5, CSS3, JavaScript, Chart.js
- **可视化**：matplotlib, Chart.js

## 📦 安装步骤

### 1. 克隆仓库

```bash
git clone https://github.com/hqtest001/price-compare.git
cd price-compare
```

### 2. 安装依赖

```bash
# 使用pip安装
pip install flask matplotlib numpy

# 或使用requirements.txt
pip install -r requirements.txt
```

## 🚀 运行方式

### 方式一：Web演示页面

```bash
# 启动Web服务器
python web_server.py

# 打开浏览器访问
http://localhost:5000
```

**Web页面功能：**
- 输入关键词搜索商品（如"机械键盘"、"蓝牙耳机"）
- 选择采集平台（京东/淘宝/拼多多）
- 查看统计摘要、推荐卡片、详细表格
- 切换到"对比分析"查看图表

### 方式二：CLI命令行工具

```bash
# 查看帮助
python cli.py --help

# 运行示例数据演示
python cli.py demo

# 搜索商品
python cli.py search 机械键盘

# 指定平台搜索
python cli.py search iPhone --platforms jd taobao

# 生成图表并导出文件
python cli.py search 蓝牙耳机 --charts --json --csv
```

**CLI命令参数：**

| 参数 | 说明 |
|------|------|
| `keyword` | 搜索关键词（必填） |
| `--platforms` | 指定采集平台（jd/taobao/pinduoduo），默认全部 |
| `--count` | 每个平台采集数量，默认8 |
| `--output` | 输出目录，默认output |
| `--charts` | 生成价格对比图表 |
| `--json` | 保存JSON结果文件 |
| `--csv` | 保存CSV结果文件 |

## 📁 项目结构

```
price-compare/
├── cli.py                    # CLI命令行入口
├── web_server.py             # Flask Web服务器
├── requirements.txt          # 依赖清单
├── price_compare/            # 核心模块
│   ├── __init__.py
│   ├── scraper.py           # 数据采集引擎（京东/淘宝/拼多多）
│   ├── processor.py         # 数据处理与性价比推荐算法
│   └── visualizer.py        # matplotlib图表生成
├── web/                      # 前端页面
│   ├── index.html           # 主页面
│   ├── style.css            # 样式文件
│   └── app.js               # 前端交互与图表
└── output/                   # 输出目录（自动生成）
    ├── price_comparison.png
    ├── value_radar.png
    └── *.json/csv
```

## 🧠 性价比评分算法

```
value_score = (
    price_score * 0.4 +
    sales_score * 0.25 +
    shop_rating_score * 0.25 +
    discount_score * 0.1
)
```

- **price_score**：价格越低分越高（归一化到0-100）
- **sales_score**：销量越高分越高（归一化到0-100）
- **shop_rating_score**：店铺评分直接映射（0-100）
- **discount_score**：折扣力度越大分越高（0-100）

## 📊 输出文件说明

运行CLI命令后，结果保存在`output/`目录：

| 文件 | 说明 |
|------|------|
| `{keyword}_result.json` | JSON格式的完整采集结果 |
| `{keyword}_result.csv` | CSV格式的商品数据 |
| `price_comparison.png` | 价格对比柱状图 |
| `value_radar.png` | Top5商品综合评分雷达图 |

## 📝 使用示例

### Web页面示例

1. 打开 http://localhost:5000
2. 点击"加载示例数据（机械键盘）"查看演示
3. 或输入关键词"蓝牙耳机"，点击"开始采集"
4. 切换到"对比分析"标签查看图表

### CLI示例

```bash
# 搜索机械键盘，生成图表和数据文件
python cli.py search 机械键盘 --charts --json --csv

# 仅搜索淘宝和拼多多
python cli.py search iPhone --platforms taobao pinduoduo

# 每个平台采集10个商品
python cli.py search 空气炸锅 --count 10
```

## 🔧 配置说明

### 平台配置

在 `price_compare/scraper.py` 中可以配置各平台的参数：

```python
PLATFORM_CONFIG = {
    "jd": {
        "name": "京东",
        "price_range": (0.9, 1.15),    # 价格系数范围
        "sales_range": (500, 80000),   # 销量范围
        "rating_range": (4.5, 4.9),    # 店铺评分范围
    },
    # ... 其他平台配置
}
```

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

**注意**：本工具仅用于学习和研究目的。实际使用时请遵守各电商平台的robots.txt规则和使用条款。
