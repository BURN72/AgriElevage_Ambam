# 🐞 Anomalies détectées (T-05)

**Auteur** : BOUHGA NJAMPOU Hermann (QA) · **Date** : 29/11/2026 · **Branche analysée** : `develop` (commit `3d4726e`)

Chaque anomalie ci-dessous est à ouvrir en **Issue GitHub** (copier le bloc). Libellés conseillés : `bug`, `priorité:haute` / `priorité:moyenne`.

| ID | Titre | Gravité | Statut |
|----|-------|:-------:|:------:|
| ANO-01 | La suite de tests ne se lance plus : applications absentes de `INSTALLED_APPS` | Bloquante | Ouverte |
| ANO-02 | Routes d'authentification (`/api/v1/auth/...`) non branchées : 404 | Bloquante | Ouverte |
| ANO-03 | Liste `api_v1_patterns` morte et nom de route `schema` déclaré deux fois | Mineure | Ouverte |
| ANO-04 | Clé secrète Django par défaut dans le code | Moyenne (sécurité) | Ouverte |
| ANO-05 | Pas de limite de 5 photos par produit ni de redimensionnement (EF-09) | Moyenne | Ouverte |

---

## ANO-01 — La suite de tests ne se lance plus : applications absentes de `INSTALLED_APPS`

**Gravité** : bloquante · **Tâche liée** : S2-15 · **Introduite par** : merge `29597ee` (PR #19, branche `laura`)

**Étapes de reproduction**
1. Pousser sur `develop` (ou toute branche suivie par la CI).
2. Ouvrir GitHub Actions → workflow **CI** → job **backend** → étape **Tests**.

**Résultat attendu** : pytest collecte et exécute tous les tests.

**Résultat obtenu** :
```
ERROR apps/dashboard/tests/test_dashboard_api.py - RuntimeError: Model class
apps.notifications.models.Notification doesn't declare an explicit app_label and
isn't in an application in INSTALLED_APPS.
ERROR apps/notifications/tests/test_notifications_api.py - RuntimeError: ...
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
```
Aucun test n'est exécuté (0 passé), la CI est rouge.

**Cause** : dans `backend/config/settings/base.py`, `INSTALLED_APPS` ne contient plus que `apps.common`, `apps.accounts` et `apps.catalog`. Avant le merge (commit `546c67c`), la liste contenait aussi `orders`, `payments`, `deliveries`, `reviews`, `notifications`, `dashboard` et `moderation`.

**Correction proposée** : rajouter les applications dans `INSTALLED_APPS` :
```python
    # Applications locales
    "apps.common",
    "apps.accounts",
    "apps.catalog",
    "apps.orders",
    "apps.payments",
    "apps.deliveries",
    "apps.reviews",
    "apps.notifications",
    "apps.dashboard",
    "apps.moderation",
```

---

## ANO-02 — Routes d'authentification non branchées : `POST /api/v1/auth/register/` renvoie 404

**Gravité** : bloquante (EF-01, EF-02) · **Tâche liée** : S1-16 · **Introduite par** : merge `29597ee`

**Étapes de reproduction**
1. Lancer l'API.
2. `POST /api/v1/auth/register/` avec `{"phone": "690000001", "password": "MotdePasse123!", "first_name": "Jean", "last_name": "Kouam"}`.

**Résultat attendu** : `201 Created` avec le compte créé.

**Résultat obtenu** : `404 Not Found` (attendu par lecture du code ; masqué en CI par ANO-01, qui empêche les tests de `test_auth.py` de s'exécuter).

**Cause** : les routes `register/`, `login/`, `refresh/`, `logout/` ont été déplacées de `apps/accounts/urls.py` vers `apps/accounts/urls_auth.py`. Ce fichier n'est inclus que dans la liste `api_v1_patterns` de `config/urls.py`, liste qui n'est **jamais utilisée** dans `urlpatterns`.

**Correction proposée** : ajouter dans `urlpatterns` de `config/urls.py` :
```python
    path("api/v1/auth/", include("apps.accounts.urls_auth")),
```

---

## ANO-03 — Code mort dans `config/urls.py` et nom de route `schema` en double

**Gravité** : mineure · **Tâche liée** : S1-16

**Constat** : `api_v1_patterns` est défini mais jamais utilisé ; il déclare aussi une route nommée `schema`, déjà déclarée dans `urlpatterns`. Si un jour la liste est branchée, `reverse("schema")` deviendra ambigu.

**Correction proposée** : garder une seule façon de déclarer les routes (soit `api_v1_patterns` inclus sous `api/v1/`, soit `urlpatterns` seul) et supprimer le doublon.

---

## ANO-04 — Clé secrète Django par défaut dans le code

**Gravité** : moyenne (sécurité, ENF-10) · **Tâche liée** : S2-11 (appui)

**Constat** : `SECRET_KEY = config("SECRET_KEY", default="changez-moi-en-developpement")` dans `settings/base.py`. Si la variable d'environnement est oubliée en production, l'application démarre avec une clé publique connue (jetons et sessions falsifiables).

**Correction proposée** : pas de valeur par défaut dans `base.py` (ou seulement dans `settings/dev.py`), pour que le démarrage échoue si `SECRET_KEY` manque en production.

---

## ANO-05 — Pas de limite de 5 photos par produit ni de redimensionnement

**Gravité** : moyenne (EF-09) · **Tâche liée** : S1-16

**Étapes de reproduction**
1. Se connecter en vendeur validé et créer un produit.
2. Envoyer 6 fois `POST /api/v1/products/{id}/images/` avec une image PNG valide.

**Résultat attendu** : la 6ᵉ photo est refusée (400), conformément à EF-09 (« jusqu'à 5 photos par produit ») ; les images sont redimensionnées.

**Résultat obtenu (lecture du code)** : `add_product_image()` dans `apps/catalog/services.py` crée la photo sans compter les photos existantes ; aucun redimensionnement n'est fait. La 6ᵉ photo (et les suivantes) est acceptée en 201.

**Correction proposée** : dans `add_product_image()`, refuser l'ajout si `product.images.count() >= 5` (ValidationError) et ajouter le redimensionnement (Pillow) ; ajouter un test dans `test_images.py`.
