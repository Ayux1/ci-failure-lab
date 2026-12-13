from app import app


def test_release_contract():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert response.text == "Version 3"
