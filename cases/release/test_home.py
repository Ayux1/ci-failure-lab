from app import app


def test_homepage_version():
    assert app.test_client().get("/").text == "Version 2"
