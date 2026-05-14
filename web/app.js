let currentData = null;
let priceChartInstance = null;
let radarChartInstance = null;
let avgPriceChartInstance = null;

const PLATFORM_MAP = {
    jd: { name: "京东", color: "#e4393c", bgColor: "rgba(228, 57, 60, 0.15)" },
    taobao: { name: "淘宝", color: "#ff5000", bgColor: "rgba(255, 80, 0, 0.15)" },
    pinduoduo: { name: "拼多多", color: "#e02e24", bgColor: "rgba(224, 46, 36, 0.15)" },
};

function switchTab(tab) {
    document.querySelectorAll(".nav-tab").forEach((t) => t.classList.remove("active"));
    document.querySelector(`.nav-tab[data-tab="${tab}"]`).classList.add("active");
    document.querySelectorAll(".tab-content").forEach((t) => t.classList.remove("active"));
    document.getElementById(`tab-${tab}`).classList.add("active");

    if (tab === "compare" && currentData) {
        renderCompareCharts();
    }
}

function formatPrice(price) {
    return `¥${price.toFixed(2)}`;
}

function formatSales(sales) {
    if (sales >= 10000) return `${(sales / 10000).toFixed(1)}万`;
    return sales.toLocaleString();
}

function getTagClass(tag) {
    if (tag.includes("性价比")) return "best-value";
    if (tag.includes("最低价")) return "lowest-price";
    if (tag.includes("评分")) return "highest-rating";
    if (tag.includes("销量")) return "top-sales";
    if (tag.includes("折扣")) return "discount";
    if (tag.includes("最低价")) return "platform-best";
    return "discount";
}

function getScoreClass(score) {
    if (score >= 70) return "high";
    if (score >= 45) return "medium";
    return "low";
}

function renderStats(stats) {
    const row = document.getElementById("stats-row");
    row.innerHTML = `
        <div class="stat-card">
            <div class="stat-label">最低价</div>
            <div class="stat-value green">${formatPrice(stats.min_price)}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">最高价</div>
            <div class="stat-value">${formatPrice(stats.max_price)}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">均价</div>
            <div class="stat-value blue">${formatPrice(stats.avg_price)}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">商品数</div>
            <div class="stat-value yellow">${stats.count}</div>
        </div>
    `;
}

function renderRecommendations(recommendations) {
    const container = document.getElementById("recommendations");
    if (!recommendations || recommendations.length === 0) {
        container.innerHTML = "";
        return;
    }

    container.innerHTML = recommendations
        .map((rec) => {
            const typeClass = rec.type;
            const icon =
                rec.type === "best_value"
                    ? "⭐"
                    : rec.type === "lowest_price"
                    ? "💰"
                    : "🌟";
            const label =
                rec.type === "best_value"
                    ? "最佳性价比"
                    : rec.type === "lowest_price"
                    ? "最低价"
                    : "最高评分";

            return `
            <div class="rec-card ${typeClass}">
                <div class="rec-type ${typeClass}">${icon} ${label}</div>
                <div class="rec-name">${rec.product_name}</div>
                <div class="rec-price">${formatPrice(rec.product_price)}</div>
                <div class="rec-reason">${rec.reason}</div>
            </div>
        `;
        })
        .join("");
}

function renderResultsTable(products) {
    const tbody = document.getElementById("results-tbody");
    document.getElementById("result-count").textContent = `共 ${products.length} 件`;

    tbody.innerHTML = products
        .map((p, i) => {
            const platformInfo = PLATFORM_MAP[p.platform] || {};
            const scoreClass = getScoreClass(p.value_score);
            const discount =
                p.original_price > p.price
                    ? ((p.original_price - p.price) / p.original_price * 100).toFixed(0)
                    : 0;

            const tagsHtml = (p.tags || [])
                .map((tag) => `<span class="tag ${getTagClass(tag)}">${tag}</span>`)
                .join("");

            return `
            <tr>
                <td class="col-rank">${i + 1}</td>
                <td class="col-platform">
                    <span class="platform-tag ${p.platform}">${platformInfo.name || p.platform}</span>
                </td>
                <td class="col-name" title="${p.name}">${p.name}</td>
                <td class="col-price price-cell">${formatPrice(p.price)}</td>
                <td class="col-original">
                    <span class="original-price">${formatPrice(p.original_price)}</span>
                    ${discount > 0 ? `<span style="color:var(--green);font-size:11px;margin-left:4px">-${discount}%</span>` : ""}
                </td>
                <td class="col-sales">${formatSales(p.sales)}</td>
                <td class="col-rating">${p.shop_rating} ⭐</td>
                <td class="col-score">
                    <div class="score-bar">
                        <div class="score-track">
                            <div class="score-fill ${scoreClass}" style="width:${p.value_score}%"></div>
                        </div>
                        <span class="score-value">${p.value_score}</span>
                    </div>
                </td>
                <td class="col-tags">${tagsHtml}</td>
            </tr>
        `;
        })
        .join("");
}

function renderSearchResults(data) {
    currentData = data;

    document.getElementById("empty-state").style.display = "none";
    document.getElementById("results-area").style.display = "block";

    renderStats(data.stats);
    renderRecommendations(data.recommendations);
    renderResultsTable(data.products);

    document.getElementById("compare-empty").style.display = "none";
    document.getElementById("compare-content").style.display = "block";
    document.getElementById("compare-keyword").textContent = `· ${data.keyword}`;
}

function renderCompareCharts() {
    if (!currentData || !currentData.products || currentData.products.length === 0) return;

    renderPriceChart();
    renderRadarChart();
    renderAvgPriceChart();
    renderCompareTable();
}

function renderPriceChart() {
    const ctx = document.getElementById("priceChart").getContext("2d");
    if (priceChartInstance) priceChartInstance.destroy();

    const products = currentData.products;
    const labels = products.map((p) => p.name.length > 14 ? p.name.slice(0, 14) + "…" : p.name);
    const prices = products.map((p) => p.price);
    const colors = products.map((p) => PLATFORM_MAP[p.platform]?.color || "#999");

    priceChartInstance = new Chart(ctx, {
        type: "bar",
        data: {
            labels,
            datasets: [
                {
                    label: "价格 (¥)",
                    data: prices,
                    backgroundColor: colors.map((c) => c + "88"),
                    borderColor: colors,
                    borderWidth: 1.5,
                    borderRadius: 4,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: "#1a1a35",
                    titleColor: "#e8e8f0",
                    bodyColor: "#9898b8",
                    borderColor: "#2a2a4a",
                    borderWidth: 1,
                    padding: 12,
                    cornerRadius: 8,
                    callbacks: {
                        label: (ctx) => `价格: ¥${ctx.raw.toFixed(2)}`,
                    },
                },
            },
            scales: {
                x: {
                    ticks: { color: "#6a6a8a", font: { size: 10 }, maxRotation: 45 },
                    grid: { color: "rgba(42, 42, 74, 0.5)" },
                },
                y: {
                    ticks: {
                        color: "#6a6a8a",
                        callback: (v) => `¥${v}`,
                    },
                    grid: { color: "rgba(42, 42, 74, 0.5)" },
                },
            },
        },
    });
}

function renderRadarChart() {
    const ctx = document.getElementById("radarChart").getContext("2d");
    if (radarChartInstance) radarChartInstance.destroy();

    const products = [...currentData.products]
        .sort((a, b) => b.value_score - a.value_score)
        .slice(0, 5);

    if (products.length < 2) return;

    const prices = currentData.products.map((p) => p.price);
    const sales = currentData.products.map((p) => p.sales);
    const maxPrice = Math.max(...prices);
    const minPrice = Math.min(...prices);
    const maxSales = Math.max(...sales);
    const minSales = Math.min(...sales);

    const datasets = products.map((p) => {
        const priceAdv =
            maxPrice > minPrice ? ((maxPrice - p.price) / (maxPrice - minPrice)) * 100 : 50;
        const salesPerf =
            maxSales > minSales ? ((p.sales - minSales) / (maxSales - minSales)) * 100 : 50;
        const shopScore = (p.shop_rating / 5) * 100;
        const discount =
            p.original_price > p.price
                ? ((p.original_price - p.price) / p.original_price) * 100
                : 0;

        const color = PLATFORM_MAP[p.platform]?.color || "#999";

        return {
            label: p.name.length > 12 ? p.name.slice(0, 12) + "…" : p.name,
            data: [priceAdv, salesPerf, shopScore, discount, p.value_score],
            borderColor: color,
            backgroundColor: color + "20",
            borderWidth: 2,
            pointBackgroundColor: color,
            pointRadius: 3,
        };
    });

    radarChartInstance = new Chart(ctx, {
        type: "radar",
        data: {
            labels: ["价格优势", "销量表现", "店铺评分", "折扣力度", "综合性价比"],
            datasets,
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        color: "#9898b8",
                        font: { size: 10 },
                        padding: 12,
                        usePointStyle: true,
                        pointStyleWidth: 8,
                    },
                },
                tooltip: {
                    backgroundColor: "#1a1a35",
                    titleColor: "#e8e8f0",
                    bodyColor: "#9898b8",
                    borderColor: "#2a2a4a",
                    borderWidth: 1,
                    padding: 12,
                    cornerRadius: 8,
                },
            },
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { color: "#6a6a8a", backdropColor: "transparent", font: { size: 9 } },
                    grid: { color: "rgba(42, 42, 74, 0.5)" },
                    pointLabels: { color: "#9898b8", font: { size: 11 } },
                    angleLines: { color: "rgba(42, 42, 74, 0.5)" },
                },
            },
        },
    });
}

function renderAvgPriceChart() {
    const ctx = document.getElementById("avgPriceChart").getContext("2d");
    if (avgPriceChartInstance) avgPriceChartInstance.destroy();

    const platformGroups = {};
    currentData.products.forEach((p) => {
        if (!platformGroups[p.platform]) {
            platformGroups[p.platform] = { prices: [], sales: [] };
        }
        platformGroups[p.platform].prices.push(p.price);
        platformGroups[p.platform].sales.push(p.sales);
    });

    const platforms = Object.keys(platformGroups);
    const avgPrices = platforms.map((p) => {
        const prices = platformGroups[p].prices;
        return prices.reduce((a, b) => a + b, 0) / prices.length;
    });
    const avgSales = platforms.map((p) => {
        const sales = platformGroups[p].sales;
        return sales.reduce((a, b) => a + b, 0) / sales.length;
    });

    avgPriceChartInstance = new Chart(ctx, {
        type: "bar",
        data: {
            labels: platforms.map((p) => PLATFORM_MAP[p]?.name || p),
            datasets: [
                {
                    label: "均价 (¥)",
                    data: avgPrices,
                    backgroundColor: platforms.map((p) => (PLATFORM_MAP[p]?.color || "#999") + "88"),
                    borderColor: platforms.map((p) => PLATFORM_MAP[p]?.color || "#999"),
                    borderWidth: 1.5,
                    borderRadius: 6,
                    yAxisID: "y",
                },
                {
                    label: "平均销量",
                    data: avgSales,
                    type: "line",
                    borderColor: "#f59e0b",
                    backgroundColor: "rgba(245, 158, 11, 0.1)",
                    borderWidth: 2,
                    pointRadius: 5,
                    pointBackgroundColor: "#f59e0b",
                    yAxisID: "y1",
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: {
                        color: "#9898b8",
                        font: { size: 11 },
                        usePointStyle: true,
                        padding: 16,
                    },
                },
                tooltip: {
                    backgroundColor: "#1a1a35",
                    titleColor: "#e8e8f0",
                    bodyColor: "#9898b8",
                    borderColor: "#2a2a4a",
                    borderWidth: 1,
                    padding: 12,
                    cornerRadius: 8,
                },
            },
            scales: {
                x: {
                    ticks: { color: "#9898b8", font: { size: 12, weight: 600 } },
                    grid: { color: "rgba(42, 42, 74, 0.5)" },
                },
                y: {
                    position: "left",
                    ticks: {
                        color: "#6a6a8a",
                        callback: (v) => `¥${v.toFixed(0)}`,
                    },
                    grid: { color: "rgba(42, 42, 74, 0.5)" },
                    title: { display: true, text: "均价 (¥)", color: "#6a6a8a" },
                },
                y1: {
                    position: "right",
                    ticks: { color: "#6a6a8a" },
                    grid: { display: false },
                    title: { display: true, text: "平均销量", color: "#6a6a8a" },
                },
            },
        },
    });
}

function renderCompareTable() {
    const products = [...currentData.products]
        .sort((a, b) => b.value_score - a.value_score)
        .slice(0, 8);

    if (products.length === 0) return;

    const thead = document.getElementById("compare-thead");
    const tbody = document.getElementById("compare-tbody");

    thead.innerHTML = `<tr><th>指标</th>${products.map((p) => `<th>${p.name.length > 16 ? p.name.slice(0, 16) + "…" : p.name}<br><span class="platform-tag ${p.platform}" style="font-size:10px">${PLATFORM_MAP[p.platform]?.name}</span></th>`).join("")}</tr>`;

    const metrics = [
        { key: "price", label: "价格", format: (v) => `¥${v.toFixed(2)}`, lower: true },
        { key: "original_price", label: "原价", format: (v) => `¥${v.toFixed(2)}`, lower: true },
        { key: "sales", label: "销量", format: (v) => formatSales(v), lower: false },
        { key: "shop_rating", label: "店铺评分", format: (v) => `${v} ⭐`, lower: false },
        { key: "value_score", label: "性价比评分", format: (v) => v.toFixed(1), lower: false },
    ];

    const rows = metrics.map((metric) => {
        const values = products.map((p) => p[metric.key]);
        const bestVal = metric.lower ? Math.min(...values) : Math.max(...values);

        const cells = products
            .map((p, i) => {
                const isBest = p[metric.key] === bestVal;
                return `<td class="${isBest ? "best" : ""}">${metric.format(p[metric.key])}</td>`;
            })
            .join("");

        return `<tr><td>${metric.label}</td>${cells}</tr>`;
    });

    tbody.innerHTML = rows.join("");
}

async function doSearch() {
    const keyword = document.getElementById("keyword-input").value.trim();
    if (!keyword) return;

    const platforms = [];
    document.querySelectorAll(".platform-chip.active input").forEach((cb) => {
        platforms.push(cb.value);
    });

    const btn = document.getElementById("search-btn");
    const btnText = btn.querySelector(".btn-text");
    const btnLoading = btn.querySelector(".btn-loading");

    btnText.style.display = "none";
    btnLoading.style.display = "inline-flex";
    btn.disabled = true;

    try {
        const resp = await fetch("/api/search", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ keyword, platforms }),
        });

        const data = await resp.json();
        if (data.error) {
            alert(data.error);
            return;
        }

        renderSearchResults(data);
    } catch (err) {
        console.error("搜索失败:", err);
        alert("搜索请求失败，请确认服务器正在运行");
    } finally {
        btnText.style.display = "inline";
        btnLoading.style.display = "none";
        btn.disabled = false;
    }
}

async function loadDemo() {
    const btn = document.querySelector(".demo-btn");
    if (btn) {
        btn.textContent = "加载中...";
        btn.disabled = true;
    }

    try {
        const resp = await fetch("/api/demo");
        const data = await resp.json();
        renderSearchResults(data);
        document.getElementById("keyword-input").value = data.keyword || "机械键盘";
    } catch (err) {
        console.error("加载示例失败:", err);
        alert("加载示例数据失败，请确认服务器正在运行");
    } finally {
        if (btn) {
            btn.textContent = "📋 加载示例数据（机械键盘）";
            btn.disabled = false;
        }
    }
}

document.getElementById("keyword-input").addEventListener("keydown", (e) => {
    if (e.key === "Enter") doSearch();
});

document.querySelectorAll(".platform-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
        chip.classList.toggle("active");
        const cb = chip.querySelector("input");
        cb.checked = !cb.checked;
    });
});
