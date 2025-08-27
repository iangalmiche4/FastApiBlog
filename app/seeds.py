from __future__ import annotations
import csv, re
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import select
from .models import User, Post

DATA_DIR = Path(__file__).resolve().parent / "data"

def _sniff_dialect(f):
    sample = f.read(4096)
    f.seek(0)
    try:
        # accepte ; , tab | ,
        return csv.Sniffer().sniff(sample, delimiters=";,|\t,")
    except csv.Error:
        return csv.excel

def _normalize(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.strip().lower())

def _read_csv_rows(path: Path):
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        dialect = _sniff_dialect(f)
        reader = csv.DictReader(f, dialect=dialect)
        return list(reader)

def seed_from_csv_if_empty(db: Session) -> None:
    # ne seed que si la base est vide
    has_users = db.execute(select(User.id)).first()
    if has_users:
        return
    users_csv = DATA_DIR / "users.csv"
    posts_csv = DATA_DIR / "posts.csv"

    if users_csv.exists():
        rows = _read_csv_rows(users_csv)
        users = []
        for row in rows:
            lower = { _normalize(k): v for k, v in row.items() if k is not None }
            name = (lower.get("name") or "").strip()
            if not name:
                fn = (lower.get("first_name") or "").strip()
                ln = (lower.get("last_name") or "").strip()
                if fn or ln:
                    name = (fn + " " + ln).strip()
            if not name:
                name = (lower.get("username") or "").strip()
            email = (lower.get("email") or "").strip()
            if not name or not email:
                raise ValueError(f"users.csv: champs requis manquants (name/email) dans la ligne: {row}")
            uid_raw = lower.get("id")
            uid = int(uid_raw) if uid_raw not in (None, "") else None
            users.append(User(id=uid, name=name, email=email))
        if users:
            db.add_all(users)
            db.commit()
    if posts_csv.exists():
        rows = _read_csv_rows(posts_csv)
        posts = []
        for row in rows:
            lower = { _normalize(k): v for k, v in row.items() if k is not None }
            title = (lower.get("title") or "").strip()
            content = (lower.get("content") or "").strip()
            uid_raw = lower.get("user_id") or lower.get("author_id")
            if uid_raw in (None, ""):
                raise ValueError(f"posts.csv: user_id/author_id manquant pour la ligne: {row}")
            user_id = int(uid_raw)
            pid_raw = lower.get("id")
            pid = int(pid_raw) if pid_raw not in (None, "") else None
            posts.append(Post(id=pid, title=title, content=content, user_id=user_id))
        if posts:
            db.add_all(posts)
            db.commit()
