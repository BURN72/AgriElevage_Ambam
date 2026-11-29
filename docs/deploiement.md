# Déploiement et CI/CD

## Vue d'ensemble

| Élément | Service | Déclencheur |
|---|---|---|
| Front (React/PWA) | Cloudflare (Workers + static assets) | push sur `main` (production) ou `develop` (préproduction, worker `-staging`) |
| API (Django) | Render (offre gratuite) | push sur `main`, seulement si la CI GitHub est verte |
| Base PostgreSQL | Neon (offre gratuite) | — |
| Images | Cloudinary | — |

```
branche perso ──PR──► develop ──PR──► main
   │ CI                │ CI + front préprod   │ CI + front prod + API Render
```

- **CI** (`.github/workflows/ci.yml`) : sur chaque push de branche personnelle et chaque PR vers `develop`/`main` : ruff, black, `manage.py check`, migrations à jour, tests sur PostgreSQL 16 avec couverture, contrôle de la config de production (`check --deploy`, `collectstatic`), tests et build du front, `pip-audit`, `npm audit`, recherche de secrets (gitleaks).
- **CD** (`.github/workflows/deploy.yml`) : sur `main` et `develop`, rejoue la CI puis publie le front. Sur `main`, il attend ensuite que `/api/health/` réponde (Render redéploie via `autoDeployTrigger: checksPass`).
- Dependabot ouvre chaque semaine des PR de mises à jour vers `develop`.

## Mise en place (une seule fois, par Gildas ou Laura)

### 1. Neon (base)
1. Créer un projet sur neon.tech, région la plus proche (Europe).
2. Copier l'URL de connexion (`postgresql://…?sslmode=require`) : ce sera `DATABASE_URL`.

### 2. Render (API)
1. New → Blueprint → choisir le dépôt ; Render lit `render.yaml`.
2. Renseigner les variables marquées `sync: false` :
   - `DATABASE_URL` : l'URL Neon
   - `ALLOWED_HOSTS` : `agrielevage-api.onrender.com` (le nom réel du service)
   - `CORS_ALLOWED_ORIGINS` : `https://agrielevage-ambam.<compte>.workers.dev` (plus le domaine final)
   - `CSRF_TRUSTED_ORIGINS` : `https://agrielevage-api.onrender.com`
   - `CLOUDINARY_URL`
   - Plus tard : variables CamPay et SMS de `backend/.env.example`.
3. `SECRET_KEY` est générée par Render. Les migrations tournent au démarrage.
4. Créer l'administrateur : onglet Shell de Render (ou en local avec `DATABASE_URL` Neon) : `python manage.py createsuperuser`.

### 3. Cloudflare (front)
1. Workers & Pages → Create → « Upload your static files » : nommer le projet `agrielevage-ambam`. L'adresse est `agrielevage-ambam.<compte>.workers.dev`.
2. Créer un jeton API (modèle « Edit Cloudflare Workers ») et noter l'*Account ID*.
3. La config est dans `frontend/wrangler.jsonc` (dossier `dist`, routage SPA). Le worker de préproduction (`agrielevage-ambam-staging`) est créé au premier déploiement de `develop`.

### 4. GitHub (Settings → Environments)
Créer deux environnements, `production` et `staging`, puis :

| Type | Nom | Valeur |
|---|---|---|
| Secret (dépôt) | `CLOUDFLARE_API_TOKEN` | jeton Cloudflare |
| Secret (dépôt) | `CLOUDFLARE_ACCOUNT_ID` | identifiant du compte |
| Variable (dépôt) | `CLOUDFLARE_PROJECT_NAME` | `agrielevage-ambam` |
| Variable (env.) | `VITE_API_URL` | `https://agrielevage-api.onrender.com/api/v1` |
| Variable (env. `production`) | `API_BASE_URL` | `https://agrielevage-api.onrender.com` |

Protéger `main` et `develop` (Settings → Branches) : PR obligatoire et jobs CI requis (`Back-end (lint, migrations, tests)`, `Front-end (tests, build)`).
Pour la production, ajouter une relecture obligatoire dans l'environnement `production`.

## Vérifier un déploiement
- `GET https://<api>/api/health/` → `{"status":"ok","database":"up"}`
- `https://<api>/api/docs/` (Swagger), `https://<api>/admin/`
- Le front charge les produits sans erreur CORS.

## Limites de l'offre gratuite
- L'API s'endort après 15 min d'inactivité : premier appel ~1 min. Un cron externe sur `/api/health/` (ex. toutes les 10 min) évite cela.
- Le disque Render est éphémère : aucune image ne doit y être stockée (Cloudinary).
- Neon gratuit se met en veille ; la première requête est plus lente.
- Hébergement hors du Cameroun : voir le point ouvert sur l'autorisation d'hébergement transfrontalier dans `docs/06-registre-des-decisions.md`.

## Retour arrière
- Front : Cloudflare Pages → Deployments → *Rollback*.
- API : Render → Events → *Rollback* sur le déploiement précédent. Une migration appliquée doit être annulée à la main (`migrate <app> <numéro>`) : garder les migrations rétro-compatibles.

## Reproduire la CI en local
```bash
cd backend && ruff check . && black --check . && python manage.py makemigrations --check --dry-run && pytest
cd ../frontend && npm ci && npm test && npm run build
```
