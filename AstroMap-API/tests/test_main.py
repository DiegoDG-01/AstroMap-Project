def test_get_redirect(client):
    response = client.get("/")
    assert response.status_code == 200


def test_get_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_get_response(client):
    response = client.get("/health")
    assert response.content == b'{"status":"OK"}'
