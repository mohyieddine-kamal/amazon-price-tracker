from alert import send_telegram_alert
from config import load_products
from db import get_last_price, init_db, insert_price
from price import format_price, parse_price


def get_product_info(page, url: str) -> dict:
    page.goto(url, wait_until="domcontentloaded", timeout=30000)

    title = page.locator("span#productTitle").first.inner_text().strip()

    # Amazon shows the price in several places, some empty: take the first
    # non-empty .a-offscreen value, which holds the full formatted price.
    candidates = page.locator(".a-price .a-offscreen").all_inner_texts()
    price_text = next((c for c in candidates if c.strip()), None)
    if price_text is None:
        raise ValueError("no price found on the page (product unavailable or layout changed)")

    return {"title": title, "price": parse_price(price_text)}


def check_product(page, conn, product: dict) -> None:
    url = product["url"]
    label = product.get("label", url)

    try:
        info = get_product_info(page, url)
    except Exception as error:
        print(f"[{label}] scraping failed: {error}")
        send_telegram_alert(f"Price tracker: scraping failed for {label}\n{error}")
        return

    last_price = get_last_price(conn, url)
    print(f"[{label}] last known: {last_price} | current: {info['price']}")

    if last_price is not None and info["price"] < last_price:
        message = (
            f"Price drop!\n{info['title']}\n"
            f"{format_price(last_price)} -> {format_price(info['price'])}\n{url}"
        )
        print(message)
        send_telegram_alert(message)

    # Record every scrape, so the history is built even without a drop
    insert_price(conn, info["title"], url, info["price"])


def job() -> None:
    products = load_products()
    if not products:
        print("No products configured. Copy products.example.json to products.json and edit it.")
        return

    # Imported here so the rest of the module (and the tests) do not need Playwright
    from playwright.sync_api import sync_playwright

    conn = init_db()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            try:
                page = browser.new_page()
                for product in products:
                    check_product(page, conn, product)
            finally:
                browser.close()
    finally:
        conn.close()


if __name__ == "__main__":
    job()
