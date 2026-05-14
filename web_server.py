import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, send_from_directory
from price_compare.scraper import scrape_products, get_demo_data
from price_compare.processor import process_products

app = Flask(
    __name__,
    static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), "web"),
    static_url_path="/static",
)

WEB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")


@app.route("/")
def index():
    return send_from_directory(WEB_DIR, "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(WEB_DIR, path)


@app.route("/api/demo", methods=["GET"])
def demo():
    demo = get_demo_data()
    result = process_products(demo["products"])
    result["keyword"] = demo["keyword"]
    return jsonify(result)


@app.route("/api/search", methods=["POST"])
def search():
    data = request.get_json()
    if not data or not data.get("keyword"):
        return jsonify({"error": "请提供搜索关键词"}), 400

    keyword = data["keyword"].strip()
    if not keyword:
        return jsonify({"error": "搜索关键词不能为空"}), 400

    platforms = data.get("platforms", ["jd", "taobao", "pinduoduo"])
    valid_platforms = [p for p in platforms if p in ("jd", "taobao", "pinduoduo")]
    if not valid_platforms:
        valid_platforms = ["jd", "taobao", "pinduoduo"]

    products = scrape_products(keyword, valid_platforms)
    result = process_products(products)
    result["keyword"] = keyword

    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
