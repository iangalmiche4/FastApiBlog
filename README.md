# FastAPI Blog API

API REST **Users & Posts** (FastAPI + SQLAlchemy + SQLite).  
Les données sont chargées au démarrage depuis `app/data/users.csv` et `app/data/posts.csv`.

- **Swagger (local)** : `http://localhost:8000/docs`  
- **ReDoc (local)** : `http://localhost:8000/redoc`  
- **Prod (Cloud Run)** : https://fastapi-blog-api-904183045115.europe-west1.run.app/docs
- **(Terraform) Récupérer l’URL** : `terraform output -raw service_uri`

---

## Sommaire
- [FastAPI Blog API](#fastapi-blog-api)
  - [Sommaire](#sommaire)
  - [Installation \& Lancement](#installation--lancement)
  - [Modèle de données](#modèle-de-données)
  - [Référence API](#référence-api)
    - [Users](#users)
      - [GET `/users`](#get-users)
      - [POST `/users`](#post-users)
      - [GET `/users/{user_id}`](#get-usersuser_id)
      - [PUT `/users/{user_id}`](#put-usersuser_id)
      - [DELETE `/users/{user_id}`](#delete-usersuser_id)
    - [Posts](#posts)
      - [GET `/posts`](#get-posts)
      - [POST `/users/{user_id}/posts`](#post-usersuser_idposts)
      - [GET `/posts/{post_id}`](#get-postspost_id)
      - [PUT `/posts/{post_id}`](#put-postspost_id)
      - [DELETE `/posts/{post_id}`](#delete-postspost_id)
  - [Pagination \& Filtres — mode d'emploi](#pagination--filtres--mode-demploi)
  - [Workflows courants](#workflows-courants)
  - [Codes d’erreur \& Validation](#codes-derreur--validation)
  - [Docker (exécution locale)](#docker-exécution-locale)
  - [Tests](#tests)
  - [Déploiement Cloud Run (gcloud)](#déploiement-cloud-run-gcloud)
    - [Résumé des commandes :](#résumé-des-commandes-)

---

## Installation & Lancement

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Modèle de données

**User**
- `id: int`
- `name: str`
- `email: EmailStr` (**unique**)
- `is_active: bool` (défaut `true`)
- `created_at: datetime`
- Relation : **1 user → N posts** (suppression en cascade)

**Post**
- `id: int`
- `title: str`
- `content: str`
- `is_published: bool` (défaut `false`)
- `created_at: datetime`
- `user_id: int`

---

## Référence API

### Users

#### GET `/users`
Liste des utilisateurs (pagination simple).
- `limit` *(int, 1–200, défaut 50)* : nombre max d’éléments
- `offset` *(int, ≥0, défaut 0)* : décalage

```bash
curl "http://localhost:8000/users?limit=10&offset=0"
```

#### POST `/users`
Créer un utilisateur.

```bash
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{"name":"Jane Doe","email":"jane.doe@example.com"}'
```

#### GET `/users/{user_id}`
Détail d’un utilisateur **avec ses posts**.

```bash
curl "http://localhost:8000/users/1"
```

#### PUT `/users/{user_id}`
Mettre à jour un utilisateur (champs omis = inchangés).

```bash
curl -X PUT "http://localhost:8000/users/1" \
  -H "Content-Type: application/json" \
  -d '{"name":"Jane D.","is_active": false}'
```

#### DELETE `/users/{user_id}`
Supprimer l’utilisateur (**et ses posts** via cascade).

```bash
curl -X DELETE "http://localhost:8000/users/1" -i
```

---

### Posts

#### GET `/posts`
**Liste paginée** avec **filtres**. Réponse :

```json
{
  "total": 123,
  "limit": 20,
  "offset": 0,
  "items": [ { "id": 1, "user_id": 7, "title": "...", "content": "...", "is_published": true, "created_at": "..." } ]
}
```

**Query params**
- `limit` *(int, 1–200, défaut 50)* : taille de page
- `offset` *(int, ≥0, défaut 0)* : décalage (page)
  - Page 1 → `offset=0`
  - Page 2 → `offset=limit` (ex. 50)
  - Page 3 → `offset=2*limit`, etc.
- `user_id` *(int, optionnel)* : filtrer par auteur (**laisser vide** pour ne pas filtrer)
- `q` *(string, optionnel)* : recherche **title** OU **content** (**laisser vide** pour ne pas filtrer)
- `is_published` *(bool, optionnel)* : `true`/`false` (**laisser vide** pour ne pas filtrer)

**Exemples**
```bash
# 1) Sans filtre (première page)
curl "http://localhost:8000/posts?limit=200&offset=0"

# 2) Page suivante
curl "http://localhost:8000/posts?limit=200&offset=200"

# 3) Filtrer par auteur
curl "http://localhost:8000/posts?limit=20&offset=0&user_id=7"

# 4) Rechercher un mot-clé
curl "http://localhost:8000/posts?limit=20&offset=0&q=promo"

# 5) Uniquement publiés
curl "http://localhost:8000/posts?limit=20&offset=0&is_published=true"

# 6) Combiner filtres + pagination
curl "http://localhost:8000/posts?limit=20&offset=0&user_id=7&is_published=true&q=promo"
```

#### POST `/users/{user_id}/posts`
Créer un post pour un user.

```bash
curl -X POST "http://localhost:8000/users/7/posts" \
  -H "Content-Type: application/json" \
  -d '{"title":"Hello","content":"World","is_published": true}'
```

#### GET `/posts/{post_id}`
Récupérer un post spécifique.

```bash
curl "http://localhost:8000/posts/11"
```

#### PUT `/posts/{post_id}`
Mettre à jour un post (publier/dépublier, changer d’auteur, éditer le contenu).

```bash
# Publier un post
curl -X PUT "http://localhost:8000/posts/11" \
  -H "Content-Type: application/json" \
  -d '{"is_published": true}'

# Changer le propriétaire (user_id) + publier
curl -X PUT "http://localhost:8000/posts/11" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 8, "is_published": true}'
```

#### DELETE `/posts/{post_id}`
Supprimer un post.

```bash
curl -X DELETE "http://localhost:8000/posts/11" -i
```

---

## Pagination & Filtres — mode d'emploi

- **Pagination**
  - `limit` = taille de page (1–200)
  - `offset` = nombre d’éléments ignorés avant de commencer
  - Exemple page 3 (taille 50) → `limit=50&offset=100`
- **Filtres (facultatifs)**
  - `user_id` : garder les posts d’un auteur précis
  - `q` : recherche plein-texte dans `title`/`content`
  - `is_published` : `true` pour publiés, `false` pour non publiés
  - **Laisser vide** = pas de filtre

---

## Workflows courants

- **Publier un post**  
  `PUT /posts/{id}` avec `{"is_published": true}`

- **Dépublier un post**  
  `PUT /posts/{id}` avec `{"is_published": false}`

- **Changer le propriétaire d’un post**  
  `PUT /posts/{id}` avec `{"user_id": <id_user_existant>}`

- **Lister seulement les publiés**  
  `GET /posts?is_published=true&limit=20&offset=0`

---

## Codes d’erreur & Validation

- **422 Unprocessable Entity** : validation Pydantic (ex. email invalide, `title` vide, etc.)
- **404 Not Found** : user/post introuvable
- **409 Conflict** : email déjà utilisé (création / mise à jour user)
- **204 No Content** : suppression réussie (DELETE)

---

## Docker (exécution locale)

```bash
docker build -t fastapi-blog-api .
docker run -p 8080:8080 fastapi-blog-api

# Swagger: http://localhost:8080/docs
```
---

## Tests

```bash
python -m pytest -q
```

---

## Déploiement Cloud Run (gcloud)

### Résumé des commandes :

```bash
PROJECT_ID="$(gcloud config get-value project)"
REGION="europe-west1"
REPO="blogapi-repo"
IMAGE_NAME="fastapi-blog-api"
TAG="v1"
IMAGE_URI="$REGION-docker.pkg.dev/$PROJECT_ID/$REPO/$IMAGE_NAME:$TAG"

# Activer les APIs
gcloud services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com

# Créer le dépôt
gcloud artifacts repositories create "$REPO" \
  --repository-format=docker \
  --location="$REGION"

# Build & push de l'image Docker
gcloud builds submit --tag "$IMAGE_URI" .

# Déployer sur Cloud Run (public)
gcloud run deploy "$IMAGE_NAME" \
  --image "$IMAGE_URI" \
  --region "$REGION" \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --set-env-vars APP_DB_PATH=/tmp/app.db
```