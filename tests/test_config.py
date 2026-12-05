import json

from config import load_products


def test_missing_file_returns_empty(tmp_path):
    assert load_products(str(tmp_path / "nope.json")) == []


def test_list_of_strings(tmp_path):
    path = tmp_path / "products.json"
    path.write_text(json.dumps(["https://example.com/a"]))
    products = load_products(str(path))
    assert products == [{"url": "https://example.com/a", "label": "https://example.com/a"}]


def test_objects_with_labels(tmp_path):
    path = tmp_path / "products.json"
    path.write_text(json.dumps({"products": [{"label": "Mouse", "url": "https://example.com/m"}]}))
    assert load_products(str(path)) == [{"url": "https://example.com/m", "label": "Mouse"}]
