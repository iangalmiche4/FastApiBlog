from __future__ import annotations
from fastapi import APIRouter, Depends, status, Query
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from .. import schemas, crud
from ..db import SessionLocal

router = APIRouter(tags=["posts"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/posts", response_model=schemas.PostListOut)
def list_posts(
    limit: int = Query(50, ge=1, le=200, description="Nombre max d'éléments renvoyés"),
    offset: int = Query(0, ge=0, description="Décalage de pagination"),
    user_id: Optional[int] = Query(None, description="Filtrer par auteur"),
    q: Optional[str] = Query(None, min_length=1, description="Recherche dans titre/contenu"),
    is_published: Optional[bool] = Query(None, description="Filtrer par publication"),
    db: Session = Depends(get_db),
):
    items, total = crud.list_posts(
        db, limit=limit, offset=offset, user_id=user_id, q=q, is_published=is_published
    )
    return {"total": total, "limit": limit, "offset": offset, "items": items}

@router.post("/users/{user_id}/posts", response_model=schemas.PostOut, status_code=status.HTTP_201_CREATED)
def create_post_for_user(user_id: int, payload: schemas.PostCreate, db: Session = Depends(get_db)):
    return crud.create_post_for_user(db, user_id, payload)

@router.get("/posts/{post_id}", response_model=schemas.PostOut)
def get_post(post_id: int, db: Session = Depends(get_db)):
    return crud.get_post(db, post_id)

@router.put("/posts/{post_id}", response_model=schemas.PostOut)
def update_post(post_id: int, payload: schemas.PostUpdate, db: Session = Depends(get_db)):
    return crud.update_post(db, post_id, payload)

@router.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: Session = Depends(get_db)):
    crud.delete_post(db, post_id)
    return None
