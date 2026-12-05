import db
import scraper


class FakePage:
    pass


def setup_db(tmp_path):
    return db.init_db(str(tmp_path / "test.db"))


def test_price_drop_sends_alert(tmp_path, monkeypatch):
    conn = setup_db(tmp_path)
    url = "https://example.com/p"
    db.insert_price(conn, "Mouse", url, 20.0)

    monkeypatch.setattr(scraper, "get_product_info", lambda page, u: {"title": "Mouse", "price": 18.0})
    sent = []
    monkeypatch.setattr(scraper, "send_telegram_alert", lambda msg: sent.append(msg) or True)

    scraper.check_product(FakePage(), conn, {"url": url, "label": "Mouse"})

    assert len(sent) == 1
    assert "Price drop!" in sent[0]
    assert db.get_last_price(conn, url) == 18.0
    conn.close()


def test_no_drop_no_alert(tmp_path, monkeypatch):
    conn = setup_db(tmp_path)
    url = "https://example.com/p"
    db.insert_price(conn, "Mouse", url, 20.0)

    monkeypatch.setattr(scraper, "get_product_info", lambda page, u: {"title": "Mouse", "price": 25.0})
    sent = []
    monkeypatch.setattr(scraper, "send_telegram_alert", lambda msg: sent.append(msg) or True)

    scraper.check_product(FakePage(), conn, {"url": url, "label": "Mouse"})

    assert sent == []
    assert db.get_last_price(conn, url) == 25.0
    conn.close()


def test_scraping_failure_alerts_and_records_nothing(tmp_path, monkeypatch):
    conn = setup_db(tmp_path)
    url = "https://example.com/p"

    def boom(page, u):
        raise ValueError("no price found")

    monkeypatch.setattr(scraper, "get_product_info", boom)
    sent = []
    monkeypatch.setattr(scraper, "send_telegram_alert", lambda msg: sent.append(msg) or True)

    scraper.check_product(FakePage(), conn, {"url": url, "label": "Mouse"})

    assert len(sent) == 1
    assert "scraping failed" in sent[0]
    assert db.get_last_price(conn, url) is None
    conn.close()
