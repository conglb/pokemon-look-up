import time
import requests
import uvicorn
from app import models
from app.models import SessionLocal, Pokemon, Type, Ability


def upsert_type(db, name):
    t = db.query(Type).filter_by(name=name).first()
    if not t:
        t = Type(name=name)
        db.add(t)
        db.commit()
        db.refresh(t)
    return t


def upsert_ability(db, name):
    a = db.query(Ability).filter_by(name=name).first()
    if not a:
        a = Ability(name=name)
        db.add(a)
        db.commit()
        db.refresh(a)
    return a


def upsert_pokemon(db, data):
    p = db.query(Pokemon).filter_by(id=data["id"]).first()
    if not p:
        p = Pokemon(
            id=data["id"],
            name=data["name"],
            base_experience=data.get("base_experience"),
            height=data.get("height"),
            weight=data.get("weight"),
            image_url=data.get("image_url"),
        )
        db.add(p)
        db.commit()
        db.refresh(p)
    else:
        p.name = data["name"]
        p.base_experience = data.get("base_experience")
        p.height = data.get("height")
        p.weight = data.get("weight")
        p.image_url = data.get("image_url")
        db.commit()
        db.refresh(p)

    # set types
    p.types = []
    for tname in data.get("types", []):
        t = upsert_type(db, tname)
        if t not in p.types:
            p.types.append(t)

    # set abilities
    p.abilities = []
    for aname in data.get("abilities", []):
        a = upsert_ability(db, aname)
        if a not in p.abilities:
            p.abilities.append(a)

    db.commit()
    return p


def fetch_pokemon(pid: int):
    url = f"https://pokeapi.co/api/v2/pokemon/{pid}"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    d = r.json()
    image_url = None
    try:
        image_url = d["sprites"]["other"]["official-artwork"]["front_default"]
    except Exception:
        image_url = d.get("sprites", {}).get("front_default")
    return {
        "id": d["id"],
        "name": d["name"],
        "base_experience": d.get("base_experience"),
        "height": d.get("height"),
        "weight": d.get("weight"),
        "image_url": image_url,
        "types": [t["type"]["name"] for t in d.get("types", [])],
        "abilities": [a["ability"]["name"] for a in d.get("abilities", [])],
    }


def run_etl():
    models.init_db()
    db = SessionLocal()
    try:
        for pid in range(1, 21):
            try:
                data = fetch_pokemon(pid)
                upsert_pokemon(db, data)
                time.sleep(0.1)
                print(f"Processed {pid}: {data['name']}")
            except Exception as e:
                print(f"Failed to process {pid}: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    print("Running ETL for Pokémon 1..20")
    run_etl()
    print("Starting FastAPI server at http://0.0.0.0:8000")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)
