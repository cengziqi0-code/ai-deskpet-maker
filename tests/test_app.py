import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DESKPET_DB", str(tmp_path / "test.db"))
    from deskpet.app import app

    with TestClient(app) as c:
        yield c


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_species_listed(client):
    items = client.get("/api/species").json()["items"]
    keys = {i["key"] for i in items}
    assert {"cat", "dog", "robot"} <= keys


def test_preview_does_not_persist(client):
    resp = client.post("/api/pets/preview", json={"name": "预览喵", "species": "cat", "prompt": "活泼"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["spec"]["name"] == "预览喵"
    assert body["svg"].startswith("<svg")
    assert client.get("/api/pets").json()["items"] == []


def test_create_list_get_and_export(client):
    created = client.post(
        "/api/pets", json={"name": "阿咪", "species": "cat", "prompt": "活泼粘人"}
    ).json()
    pet_id = created["id"]
    assert pet_id is not None

    listing = client.get("/api/pets").json()["items"]
    assert len(listing) == 1
    assert listing[0]["spec"]["name"] == "阿咪"

    detail = client.get(f"/api/pets/{pet_id}").json()
    assert detail["spec"]["name"] == "阿咪"
    assert detail["svg"].startswith("<svg")

    svg_resp = client.get(f"/api/pets/{pet_id}/avatar.svg")
    assert svg_resp.status_code == 200
    assert svg_resp.headers["content-type"].startswith("image/svg+xml")

    json_resp = client.get(f"/api/pets/{pet_id}/spec.json")
    assert json_resp.status_code == 200
    assert "attachment" in json_resp.headers["content-disposition"]
    assert json_resp.json()["name"] == "阿咪"


def test_delete_pet(client):
    pet_id = client.post("/api/pets", json={"name": "临时", "species": "dog"}).json()["id"]
    assert client.delete(f"/api/pets/{pet_id}").json() == {"ok": True}
    assert client.get(f"/api/pets/{pet_id}").status_code == 404
    assert client.delete(f"/api/pets/{pet_id}").status_code == 404


def test_index_page_served(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "AI 桌宠工坊" in resp.text
