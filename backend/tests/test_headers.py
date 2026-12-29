"""The browser rules sent with every answer."""


def test_every_answer_carries_the_browser_rules(client):
    answer = client.get("/api/me")
    assert "script-src 'self'" in answer["Content-Security-Policy"]
    assert "frame-ancestors 'none'" in answer["Content-Security-Policy"]
    assert "camera=()" in answer["Permissions-Policy"]
