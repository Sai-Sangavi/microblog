from web_ui import create_app


def test_health():
    client = create_app({"TESTING": True}).test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_index():
    client = create_app({"TESTING": True}).test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Web UI" in resp.data
