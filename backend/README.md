# DevFolio API

The backend is a Django 5 application exposing the portfolio, project, blog, contact, and owner-dashboard data through Django REST Framework.

## Stack

- Django 5
- Django REST Framework and `django-filter`
- SimpleJWT with refresh-token rotation and blacklist support
- `django-cors-headers` for the React client
- Pillow for image validation
- SQLite for local development; configure another Django database engine for production

## Setup

From this directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

The API is then available at <http://127.0.0.1:8000/api/>. Django admin is at <http://127.0.0.1:8000/admin/>.

## Environment variables

| Variable | Default | Description |
| --- | --- | --- |
| `SECRET_KEY` | Development fallback | Django signing key; set a secret value in production |
| `DEBUG` | `True` | Enables development helpers such as local media serving |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost` | Comma-separated hostnames accepted by Django |
| `CORS_ALLOWED_ORIGINS` | Local Vite URLs | Comma-separated browser origins allowed to call the API |
| `DB_ENGINE` | `django.db.backends.sqlite3` | Django database engine |
| `DB_NAME` | `db.sqlite3` | SQLite path or database name |

## Seed data

`seed_demo` creates the profile, skills, education, experience, projects, achievements, references, categories, tags, and sample blog content from the CV. It also creates the local owner account:

```text
Username: owner
Password: OwnerDemo123!
```

Use `python manage.py seed_demo --reset` to remove existing portfolio content and re-import the CV data. This is intended for a development database only.

The profile seed references `media/profile/Md_Habibul_Islam_CV_Django.pdf` as the downloadable resume.

## API reference

All paths below are relative to `/api/` and use trailing slashes.

### Public content

| Resource | Endpoints | Notes |
| --- | --- | --- |
| Profile | `GET /profile/` | Returns the public profile |
| Skills | `GET /skills/`, `GET /skills/{id}/` | Supports category, featured, search, and ordering filters |
| Experience | `GET /experiences/`, `GET /experiences/{id}/` | Ordered by display order/date |
| Education | `GET /education/`, `GET /education/{id}/` | Ordered by start year |
| Achievements | `GET /achievements/`, `GET /achievements/{id}/` | Supports category, year, search, and ordering |
| References | `GET /references/`, `GET /references/{id}/` | Public reference cards |
| Projects | `GET /projects/`, `GET /projects/{slug}/` | Supports `tech`, category, featured, search, and ordering |
| Categories/tags | `GET /categories/`, `GET /tags/` | Includes published post counts |
| Posts | `GET /posts/`, `GET /posts/{slug}/` | Public queries expose published posts only |
| Post likes | `POST /posts/{slug}/like/` | Requires `X-Visitor-Id`; toggles the visitor’s like |
| Post comments | `GET /posts/{slug}/comments/` | Returns approved root comments and replies |
| Submit comment | `POST /posts/{slug}/comments/` | Public submission; starts unapproved |
| Contact | `POST /contact/` | Public contact form submission |

### Authentication and owner operations

| Endpoint | Method | Purpose |
| --- | --- | --- |
| `/auth/login/` | `POST` | Returns access token, refresh token, and user |
| `/auth/refresh/` | `POST` | Exchanges a refresh token for a new access token |
| `/auth/logout/` | `POST` | Blacklists the submitted refresh token |
| `/auth/me/` | `GET` | Returns the authenticated owner |
| `/auth/change-password/` | `POST` | Changes the owner password |
| `/dashboard/stats/` | `GET` | Returns counts, top posts, recent comments, and monthly post totals |
| `/profile/` | `PATCH` | Updates the profile; owner only |

Authenticated owners can use `POST`, `PATCH`, and `DELETE` on the portfolio resource endpoints. Comment moderation and contact-message reads/updates/deletes are owner-only. There is intentionally no registration endpoint.

## Filtering, search, and pagination

List endpoints use DRF page-number pagination. The default page size is 10, with `page_size` supported up to 50. Posts return 6 per page and projects return 9 per page.

Common query parameters:

- `page` and `page_size` — pagination.
- `search` — searches the resource’s configured text fields.
- `ordering` — orders by an allowed field; prefix with `-` for descending order.
- Resource-specific filters such as `status`, `category`, `tag`, `tech`, `is_featured`, and `is_approved`.

The owner may request `GET /api/posts/?status=DRAFT`, `status=PUBLISHED`, or `status=all`. Visitors are always restricted to published posts.

## Security and safeguards

- JWT access tokens last 30 minutes; refresh tokens last 7 days and rotate on use.
- Safe requests are public; writes require an authenticated superuser through `IsOwnerOrReadOnly`.
- Anonymous requests are throttled globally at 20 per minute.
- Comment, contact, and like endpoints have additional scoped throttles.
- Post views use `X-Visitor-Id` and a 30-minute cooldown to avoid duplicate increments.
- Likes are unique per post and visitor and behave as a toggle.
- Public comments hide email addresses and only include approved content.
- Images are limited to 2 MB (`jpg`, `jpeg`, `png`, `webp`); resumes are PDF-only and limited to 5 MB.
- Every response includes an `X-Response-Time` header through the request middleware.

## Tests and maintenance

```powershell
python manage.py check
python manage.py test
python manage.py makemigrations
python manage.py migrate
python manage.py check --deploy
```

The six acceptance tests cover visitor write protection, the intentionally missing registration route, draft visibility, like toggling, owner post filtering by status, and owner status updates.

## Production notes

Set `DEBUG=False`, use a strong secret key, configure exact hosts/CORS origins, move away from SQLite, serve static/media files through a proper web server or storage service, and change the seeded owner password before deployment.
