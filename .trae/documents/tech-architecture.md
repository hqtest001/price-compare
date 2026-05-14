## 1. 架构设计

```mermaid
flowchart TB
    subgraph Frontend["前端层"]
        A["HTML/CSS/JS 演示网页"]
        A1["Chart.js 图表"]
    end
    subgraph Backend["后端层 (Python Flask)"]
        B["Flask API Server"]
        C["采集引擎 scraper.py"]
        D["数据处理器 processor.py"]
        E["可视化生成 visualizer.py"]
    end
    subgraph CLI["命令行层"]
        F["CLI 入口 cli.py"]
    end
    subgraph Data["数据层"]
        G["JSON 结果文件"]
        H["CSV 导出"]
    end

    A -->|HTTP请求| B
    F -->|调用| C
    F -->|调用| D
    F -->|调用| E
    B -->|调用| C
    B -->|调用| D
    C -->|原始数据| D
    D -->|处理后数据| E
    D -->|输出| G
    D -->|输出| H
    B -->|返回JSON| A
```

## 2. 技术说明

- **CLI工具**: Python 3.10+，使用 argparse 构建命令行界面
- **后端**: Flask 轻量Web服务，提供 REST API
- **前端**: 原生 HTML5 + CSS3 + JavaScript，Chart.js 图表库
- **数据处理**: pandas 数据清洗/去重/排序
- **可视化**: matplotlib（CLI图表） + Chart.js（Web图表）
- **采集方式**: 模拟数据引擎（架构支持扩展真实爬虫）

## 3. 路由定义

| 路由 | 方法 | 用途 |
|------|------|------|
| `/` | GET | 演示网页首页 |
| `/api/search` | POST | 关键词搜索采集 |
| `/api/demo` | GET | 获取示例数据 |

## 4. API 定义

### POST /api/search
请求体：
```typescript
interface SearchRequest {
  keyword: string;
  platforms?: ("jd" | "taobao" | "pinduoduo")[];
}
```

响应体：
```typescript
interface SearchResponse {
  keyword: string;
  total: number;
  products: Product[];
  stats: Stats;
  recommendations: Recommendation[];
}

interface Product {
  id: string;
  name: string;
  price: number;
  original_price: number;
  sales: number;
  shop_name: string;
  shop_rating: number;
  platform: "jd" | "taobao" | "pinduoduo";
  url: string;
  value_score: number;
  tags: string[];
}

interface Stats {
  min_price: number;
  max_price: number;
  avg_price: number;
  count: number;
}

interface Recommendation {
  product_id: string;
  reason: string;
  type: "best_value" | "lowest_price" | "highest_rating";
}
```

### GET /api/demo
响应体：同 SearchResponse，使用预设的"机械键盘"示例数据

## 5. 数据模型

```mermaid
erDiagram
    Product {
        string id PK
        string name
        float price
        float original_price
        int sales
        string shop_name
        float shop_rating
        string platform
        string url
        float value_score
        string tags
    }
    SearchResult {
        string keyword
        int total
        float min_price
        float max_price
        float avg_price
    }
    Recommendation {
        string product_id FK
        string reason
        string type
    }
    SearchResult ||--o{ Product : contains
    SearchResult ||--o{ Recommendation : has
```

## 6. 核心算法

### 性价比评分算法
```
value_score = (
    price_score * 0.4 +
    sales_score * 0.25 +
    shop_rating_score * 0.25 +
    discount_score * 0.1
)
```
- price_score: 价格越低分越高（归一化到0-100）
- sales_score: 销量越高分越高（归一化到0-100）
- shop_rating_score: 店铺评分直接映射
- discount_score: 折扣力度越大分越高
