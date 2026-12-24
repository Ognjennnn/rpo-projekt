import pytest
from flask import Flask
from app import app
from decorators import login_required, role_required


# Testni odjemalec glavne aplikacije.
@pytest.fixture
def client():
    with app.test_client() as client:
        yield client


# Preverimo, ali se stran za prijavo pravilno naloži.
def test_login_page(client):
    response = client.get("/login")
    assert response.status_code == 200


# Preverimo, ali se stran za registracijo pravilno naloži.
def test_register_page(client):
    response = client.get("/register")
    assert response.status_code == 200


# Ločena testna aplikacija za preverjanje dekoratorjev.
@pytest.fixture
def protected_client():
    test_app = Flask(__name__)
    test_app.config["TESTING"] = True
    test_app.secret_key = "test-only-secret-key"

    @test_app.route("/login", endpoint="auth.login")
    def login():
        return "Prijava"

    @test_app.route("/protected")
    @login_required
    def protected():
        return "Dostop dovoljen"

    @test_app.route("/upravnik")
    @role_required("upravnik")
    def upravnik():
        return "Dostop dovoljen: upravnik"

    @test_app.route("/stanovalec")
    @role_required("stanovalec")
    def stanovalec():
        return "Dostop dovoljen: stanovalec"

    return test_app.test_client()


# Neprijavljen uporabnik je preusmerjen na prijavo.
def test_login_required(protected_client):
    response = protected_client.get("/protected")
    assert response.status_code == 302
    assert "/login" in response.location


# Prijavljen uporabnik ima dovoljen dostop.
def test_authenticated_access(protected_client):
    with protected_client.session_transaction() as session:
        session["user_id"] = 1

    response = protected_client.get("/protected")
    assert response.status_code == 200


# Preverjanje dovoljenj za obe uporabniški vlogi.
@pytest.mark.parametrize(
    "role, route, expected_status",
    [
        ("stanovalec", "/stanovalec", 200),
        ("stanovalec", "/upravnik", 403),
        ("upravnik", "/upravnik", 200),
        ("upravnik", "/stanovalec", 403),
    ],
)
def test_role_access(
    protected_client, role, route, expected_status
):
    with protected_client.session_transaction() as session:
        session["user_id"] = 1
        session["role"] = role

    response = protected_client.get(route)
    assert response.status_code == expected_status


# Neprijavljen uporabnik nima dostopa do zaščitene strani.
def test_role_requires_login(protected_client):
    response = protected_client.get("/upravnik")
    assert response.status_code == 302
    assert "/login" in response.location
