from __future__ import annotations
from fastapi import FastAPI
from contextlib import asynccontextmanager
from .db import Base, engine, SessionLocal
from .seeds import seed_from_csv_if_empty
from .routers import users, posts

TAGS_METADATA = [
    {"name": "users", "description": "Opérations CRUD sur les utilisateurs."},
    {"name": "posts", "description": "Opérations CRUD sur les articles, **pagination** et **filtres** (`user_id`, `q`, `is_published`)."},
]

DESCRIPTION = """
API REST **Users & Posts**.

- **Users** : gestion des utilisateurs (email unique), relation 1→N avec Posts.  
- **Posts** : articles liés à un user, **pagination** & **filtres**.  
- **Données** : chargement des CSV (`app/data/users.csv` et `app/data/posts.csv`) au démarrage.
"""

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_from_csv_if_empty(db)
    finally:
        db.close()
    yield

app = FastAPI(title="Blog API", version="1.0.0", lifespan=lifespan)

# Routers
app.include_router(users.router)
app.include_router(posts.router)
