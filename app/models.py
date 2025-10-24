from sqlalchemy import create_engine, Column, Integer, String, Table, ForeignKey
from sqlalchemy.orm import relationship, sessionmaker, declarative_base

DATABASE_URL = "sqlite:///pokemon.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

pokemon_types = Table(
    "pokemon_types",
    Base.metadata,
    Column("pokemon_id", Integer, ForeignKey("pokemon.id"), primary_key=True),
    Column("type_id", Integer, ForeignKey("types.id"), primary_key=True),
)

pokemon_abilities = Table(
    "pokemon_abilities",
    Base.metadata,
    Column("pokemon_id", Integer, ForeignKey("pokemon.id"), primary_key=True),
    Column("ability_id", Integer, ForeignKey("abilities.id"), primary_key=True),
)


class Pokemon(Base):
    __tablename__ = "pokemon"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    base_experience = Column(Integer)
    height = Column(Integer)
    weight = Column(Integer)
    image_url = Column(String)
    types = relationship("Type", secondary=pokemon_types, back_populates="pokemon")
    abilities = relationship("Ability", secondary=pokemon_abilities, back_populates="pokemon")


class Type(Base):
    __tablename__ = "types"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, index=True)
    pokemon = relationship("Pokemon", secondary=pokemon_types, back_populates="types")


class Ability(Base):
    __tablename__ = "abilities"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, index=True)
    pokemon = relationship("Pokemon", secondary=pokemon_abilities, back_populates="abilities")


def init_db():
    Base.metadata.create_all(bind=engine)
