# Back-end : API Django REST

Référence : `docs/03-architecture.md` (modèle de données, routes, cycle de commande).

```
backend/
├── manage.py
├── conftest.py               # fixtures pytest partagées (client DRF, authentification)
├── pyproject.toml            # configuration pytest, ruff et black
├── config/settings/          # base.py, dev.py (défaut), prod.py, test.py
├── config/urls.py            # /api/v1/, /api/docs/ (Swagger), /api/schema/
├── apps/
│   ├── common/               # choix partagés, permissions, pagination, erreurs uniformes
│   ├── accounts/             # comptes, JWT, profils vendeur        (S1-01, S1-02, S1-03)
│   ├── catalog/              # catégories, produits, photos, filtres (S1-04, S1-05)
│   ├── orders/  payments/  deliveries/  reviews/
│   └── notifications/  dashboard/  moderation/
├── requirements.txt
└── requirements-dev.txt
```

Chaque application contient : `models.py`, `serializers.py`, `views.py`, `urls.py`,
`services.py`, `permissions.py` (si besoin) et un dossier `tests/`.

## Démarrage

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env                      # puis renseigner SECRET_KEY (et DATABASE_URL)
docker compose up -d                      # PostgreSQL locale (à la racine du dépôt)
python manage.py migrate
python manage.py runserver
```

- API : `http://localhost:8000/api/v1/`
- Swagger : `http://localhost:8000/api/docs/` · Schéma : `http://localhost:8000/api/schema/`
- Administration : `http://localhost:8000/admin/` (`python manage.py createsuperuser`)

## Qualité

```bash
pytest                                  # tests (base SQLite, aucune base requise)
coverage run -m pytest && coverage report   # couverture (objectif ≥ 70 %)
ruff check . && black --check .         # lint et formatage
python manage.py spectacular --validate # schéma OpenAPI sans erreur
```

## Routes implémentées (Sprint 0 et Sprint 1)

| Méthode | Route | Accès |
|---------|-------|-------|
| POST | `/auth/register/` | Public |
| POST | `/auth/login/`, `/auth/refresh/` | Public |
| POST | `/auth/logout/` | Connecté |
| GET, PATCH | `/users/me/` | Connecté |
| GET, PATCH | `/sellers/me/` | Vendeur |
| GET | `/sellers/{id}/` | Public (vendeurs validés) |
| GET | `/categories/` | Public |
| GET | `/products/` (recherche, filtres, tri) | Public |
| POST | `/products/` | Vendeur validé |
| GET, PATCH, DELETE | `/products/{id}/` | Public / propriétaire |
| POST, DELETE | `/products/{id}/images/` | Propriétaire |
| GET | `/sellers/me/products/` | Vendeur |

### Routes de modération (Sprint 2)

| Méthode | Route | Accès |
|---------|-------|-------|
| GET | `/admin/sellers/` (filtre `status`) | Administrateur |
| POST | `/admin/sellers/{id}/approve/`, `/reject/`, `/suspend/` | Administrateur |
| PATCH | `/admin/products/{id}/moderate/` | Administrateur |
| POST | `/reports/` | Connecté |
| GET | `/admin/reports/` | Administrateur |
| POST | `/admin/reports/{id}/resolve/` | Administrateur |
| GET | `/admin/audit-log/` | Administrateur |

Chaque action d'administration écrit une entrée au journal d'audit (règle 10).

À venir (Sprints 2 et 3) : commandes, paiements, livraisons, avis, notifications,
tableau de bord, modération. `POST /auth/password-reset/` est documenté dans
`docs/03-architecture.md` mais attend le service de SMS (tâche S3-08).

Toute erreur suit le format uniforme `{ "error": { "code", "message", "details" } }`
avec un message en français (voir `apps/common/exceptions.py`).
