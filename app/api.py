from fastapi import APIRouter, Depends, Query
from .models import SessionLocal, Pokemon, Type, Ability
from sqlalchemy.orm import Session

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/api/pokemon")
def list_pokemon(
    name: str | None = Query(None, description="Search by name (partial, case-insensitive)"),
    type: str | None = Query(None, description="Filter by type name"),
    ability: str | None = Query(None, description="Filter by ability name"),
    db: Session = Depends(get_db),
):
    """List Pokémon with optional filters:
    - name: partial, case-insensitive match against Pokémon name
    - type: filter by type name (exact)
    - ability: filter by ability name (exact)
    Multiple filters are combined with AND.
    """
    q = db.query(Pokemon)

    if name:
        # case-insensitive partial match
        q = q.filter(Pokemon.name.ilike(f"%{name}%"))

    if type:
        q = q.join(Pokemon.types).filter(Type.name == type)

    if ability:
        q = q.join(Pokemon.abilities).filter(Ability.name == ability)

    pokes = q.distinct().all()

    result = []
    for p in pokes:
        result.append(
            {
                "id": p.id,
                "name": p.name,
                "base_experience": p.base_experience,
                "height": p.height,
                "weight": p.weight,
                "image_url": p.image_url,
                "types": [t.name for t in p.types],
                "abilities": [a.name for a in p.abilities],
            }
        )
    return result


@router.get("/api/meta")
def get_meta(db: Session = Depends(get_db)):
    """Return lists of unique types and abilities present in the DB. Useful to populate filters in the UI."""
    types = [t.name for t in db.query(Type).order_by(Type.name).all()]
    abilities = [a.name for a in db.query(Ability).order_by(Ability.name).all()]
    return {"types": types, "abilities": abilities}
