import json
import os

CONFIG_FILE = os.getenv("PRODUCTS_FILE", "products.json")


def load_products(path: str | None = None) -> list[dict]:
    """Read the tracked products from a JSON file.

    Accepts either {"products": [...]} or a bare list, and each item can be a
    URL string or an object {"label": ..., "url": ...}. Missing file -> [].
    """
    path = path or CONFIG_FILE
    if not os.path.exists(path):
        return []

    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    items = data.get("products", []) if isinstance(data, dict) else data
    products = []
    for item in items:
        if isinstance(item, str):
            products.append({"url": item, "label": item})
        elif isinstance(item, dict) and item.get("url"):
            products.append({"url": item["url"], "label": item.get("label", item["url"])})
    return products
