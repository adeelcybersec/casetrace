"""The browser rules sent with every answer."""


def test_every_answer_carries_the_browser_rules(client):
    answer = client.get("/api/me")
    assert "script-src 'self'" in answer["Content-Security-Policy"]
    assert "frame-ancestors 'none'" in answer["Content-Security-Policy"]
    assert "camera=()" in answer["Permissions-Policy"]


def test_photos_may_come_only_from_the_file_store(client, settings):
    settings.STORAGE_BACKEND, settings.R2_ENDPOINT = "r2", "https://abc.r2.cloudflarestorage.com"
    policy = client.get("/api/me")["Content-Security-Policy"]
    assert "img-src 'self' data: blob: https://abc.r2.cloudflarestorage.com " in policy
    assert " https:;" not in policy
