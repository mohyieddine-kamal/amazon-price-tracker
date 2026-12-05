from db import get_last_price, init_db, insert_price


def test_insert_and_get_last_price(tmp_path):
    conn = init_db(str(tmp_path / "test.db"))
    try:
        url = "https://example.com/p"
        assert get_last_price(conn, url) is None

        insert_price(conn, "Product", url, 20.0)
        insert_price(conn, "Product", url, 18.5)

        assert get_last_price(conn, url) == 18.5
        assert get_last_price(conn, "https://example.com/other") is None
    finally:
        conn.close()
