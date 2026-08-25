from __future__ import annotations

import json
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from deskpet import db
from deskpet.avatar import build_svg
from deskpet.generator import SPECIES, generate_pet
from deskpet.paths import WEB_DIR


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="AI 桌宠工坊", version="0.1.0", lifespan=lifespan)


class PetIn(BaseModel):
    name: str = Field(default="", max_length=40)
    species: str = "cat"
    prompt: str = Field(default="", max_length=400)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/species")
def list_species() -> dict[str, Any]:
    return {
        "items": [
            {"key": key, "label": meta["label"], "emoji": meta["emoji"]}
            for key, meta in SPECIES.items()
        ]
    }


@app.post("/api/pets/preview")
def preview_pet(body: PetIn) -> dict[str, Any]:
    spec = generate_pet(body.name, body.species, body.prompt)
    return {"spec": spec, "svg": build_svg(spec)}


@app.post("/api/pets")
def create_pet(body: PetIn) -> dict[str, Any]:
    spec = generate_pet(body.name, body.species, body.prompt)
    created = db.now_iso()
    with db.connect() as conn:
        cur = conn.execute(
            "INSERT INTO pets(name, species, prompt, spec_json, created_at) VALUES (?, ?, ?, ?, ?)",
            (
                spec["name"],
                spec["species"],
                spec["prompt"],
                json.dumps(spec, ensure_ascii=False),
                created,
            ),
        )
        pet_id = cur.lastrowid
    return {"id": pet_id, "created_at": created, "spec": spec, "svg": build_svg(spec)}


def _row_to_pet(row: Any) -> dict[str, Any]:
    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "spec": json.loads(row["spec_json"]),
    }


@app.get("/api/pets")
def list_pets() -> dict[str, Any]:
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT * FROM pets ORDER BY created_at DESC, id DESC"
        ).fetchall()
    return {"items": [_row_to_pet(r) for r in rows]}


def _get_row(conn: Any, pet_id: int) -> Any:
    row = conn.execute("SELECT * FROM pets WHERE id=?", (pet_id,)).fetchone()
    if not row:
        raise HTTPException(404, "桌宠不存在")
    return row


@app.get("/api/pets/{pet_id}")
def get_pet(pet_id: int) -> dict[str, Any]:
    with db.connect() as conn:
        row = _get_row(conn, pet_id)
    pet = _row_to_pet(row)
    return {**pet, "svg": build_svg(pet["spec"])}


@app.get("/api/pets/{pet_id}/avatar.svg")
def pet_avatar(pet_id: int) -> Response:
    with db.connect() as conn:
        row = _get_row(conn, pet_id)
    svg = build_svg(json.loads(row["spec_json"]))
    return Response(content=svg, media_type="image/svg+xml")


@app.get("/api/pets/{pet_id}/spec.json")
def pet_spec(pet_id: int) -> Response:
    with db.connect() as conn:
        row = _get_row(conn, pet_id)
    spec = json.loads(row["spec_json"])
    headers = {"Content-Disposition": f'attachment; filename="deskpet-{pet_id}.json"'}
    return Response(
        content=json.dumps(spec, ensure_ascii=False, indent=2),
        media_type="application/json",
        headers=headers,
    )


@app.delete("/api/pets/{pet_id}")
def delete_pet(pet_id: int) -> dict[str, bool]:
    with db.connect() as conn:
        cur = conn.execute("DELETE FROM pets WHERE id=?", (pet_id,))
        if cur.rowcount == 0:
            raise HTTPException(404, "桌宠不存在")
    return {"ok": True}


@app.get("/")
def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.get("/styles.css")
def styles() -> FileResponse:
    return FileResponse(WEB_DIR / "styles.css", media_type="text/css")


@app.get("/app.js")
def frontend_js() -> FileResponse:
    return FileResponse(WEB_DIR / "app.js", media_type="text/javascript")
