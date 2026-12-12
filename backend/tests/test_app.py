def test_index_renders_hello_world(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Hola mundo" in response.get_data(as_text=True)


def test_health_returns_ok(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "ok"
    assert payload["service"] == "stride-api"
