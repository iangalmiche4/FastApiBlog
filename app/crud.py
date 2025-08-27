from __future__ import annotations
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import select, or_, func, and_
from fastapi import HTTPException, status
from . import models, schemas

# Users
def get_users(db: Session, limit: int = 50, offset: int = 0) -> List[models.User]:
    stmt = select(models.User).offset(offset).limit(limit)
    return list(db.scalars(stmt))

def get_user(db: Session, user_id: int) -> models.User:
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

def create_user(db: Session, data: schemas.UserCreate) -> models.User:
    # Enforce unique email
    existing = db.execute(select(models.User).where(models.User.email == data.email)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")
    user = models.User(name=data.name, email=str(data.email))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def update_user(db: Session, user_id: int, data: schemas.UserUpdate) -> models.User:
    user = get_user(db, user_id)
    if data.email is not None and data.email != user.email:
        conflict = db.scalar(
            select(models.User).where(
                and_(models.User.email == data.email, models.User.id != user_id)
            )
        )
        if conflict:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")
        user.email = str(data.email)
    if data.name is not None:
        user.name = data.name
    if data.is_active is not None:
        user.is_active = bool(data.is_active)
    db.commit()
    db.refresh(user)
    return user

def delete_user(db: Session, user_id: int) -> None:
    user = get_user(db, user_id)
    db.delete(user)
    db.commit()

# Posts
def list_posts(
    db: Session,
    limit: int = 50,
    offset: int = 0,
    user_id: Optional[int] = None,
    q: Optional[str] = None,
    is_published: Optional[bool] = None,
) -> Tuple[List[models.Post], int]:
    # --- requête items ---
    stmt = select(models.Post)
    if user_id is not None:
        stmt = stmt.where(models.Post.user_id == user_id)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            or_(
                models.Post.title.like(like),
                models.Post.content.like(like),
            )
        )
    if is_published is not None:
        stmt = stmt.where(models.Post.is_published == bool(is_published))
    # pagination
    stmt = stmt.order_by(models.Post.created_at.desc(), models.Post.id.desc())

    items = list(db.scalars(stmt.offset(offset).limit(limit)))
    count_stmt = select(func.count()).select_from(models.Post)
    if user_id is not None:
        count_stmt = count_stmt.where(models.Post.user_id == user_id)
    if q:
        like = f"%{q}%"
        count_stmt = count_stmt.where(
            or_(
                models.Post.title.like(like),
                models.Post.content.like(like),
            )
        )
    if is_published is not None:
        count_stmt = count_stmt.where(models.Post.is_published == bool(is_published))
    total = db.scalar(count_stmt) or 0
    return items, total

def get_post(db: Session, post_id: int) -> models.Post:
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return post

def create_post_for_user(db: Session, user_id: int, data: schemas.PostCreate) -> models.Post:
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    is_pub = getattr(data, "is_published", None)
    post = models.Post(
        title=data.title,
        content=data.content,
        user_id=user_id,
        is_published=bool(is_pub) if is_pub is not None else False,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return post

def update_post(db: Session, post_id: int, data: schemas.PostUpdate) -> models.Post:
    post = get_post(db, post_id)

    if data.title is not None:
        post.title = data.title
    if data.content is not None:
        post.content = data.content
    if data.is_published is not None:
        post.is_published = bool(data.is_published)
    if data.user_id is not None and data.user_id != post.user_id:
        new_owner = db.get(models.User, data.user_id)
        if not new_owner:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found (user_id)")
        post.user_id = data.user_id

    db.commit()
    db.refresh(post)
    return post

def delete_post(db: Session, post_id: int) -> None:
    post = get_post(db, post_id)
    db.delete(post)
    db.commit()
