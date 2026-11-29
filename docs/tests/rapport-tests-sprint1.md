# 🧪 Rapport de tests API et exploratoires — Sprint 1 (S1-16)

**Responsable** : BOUHGA NJAMPOU Hermann (QA) · **Appui** : MENGUE MBIAM Eliance
**Date** : 29/11/2026 · **Version testée** : branche `develop`, commit `3d4726e`
**Périmètre** : comptes (EF-01 à EF-06) et catalogue (EF-07 à EF-14)

---

## 1. Méthode

| Type de test | Outil | Statut |
|--------------|-------|--------|
| Revue des routes, vues et sérialiseurs (test statique) | Lecture du code | ✅ Réalisé |
| Exécution de la suite automatisée | GitHub Actions (pytest) | ✅ Réalisé — voir [rapport de non-régression](rapport-non-regression.md) |
| Tests API manuels | Collection Postman [`agrielevage.postman_collection.json`](agrielevage.postman_collection.json) | ⏳ Prêts, à exécuter sur l'environnement de test |
| Tests exploratoires (cas limites) | Postman / Swagger (`/api/docs/`) | ⏳ Cas identifiés ci-dessous, à exécuter |

> Les résultats indiqués « Attendu (code) » sont déduits de la lecture du code, pas encore observés en exécution. La colonne « Obtenu » sera remplie lors du passage de la collection Postman.

## 2. Endpoints couverts

| Méthode | Route | Accès | Exigence |
|---------|-------|-------|----------|
| POST | `/api/v1/auth/register/` | Public | EF-01 |
| POST | `/api/v1/auth/login/` | Public | EF-02 |
| POST | `/api/v1/auth/refresh/` | Public | EF-02 |
| POST | `/api/v1/auth/logout/` | Connecté | EF-02, ENF-07 |
| GET, PATCH | `/api/v1/users/me/` | Connecté | EF-04 |
| GET, PATCH | `/api/v1/sellers/me/` | Vendeur | EF-05 |
| GET | `/api/v1/sellers/{id}/` | Public (vendeur validé) | EF-13 |
| GET | `/api/v1/categories/` | Public | EF-07 |
| GET | `/api/v1/products/` | Public | EF-11, EF-12 |
| POST | `/api/v1/products/` | Vendeur validé | EF-08 |
| GET | `/api/v1/products/{id}/` | Public | EF-13 |
| PATCH, DELETE | `/api/v1/products/{id}/` | Propriétaire | EF-10 |
| POST, DELETE | `/api/v1/products/{id}/images/` | Propriétaire | EF-09 |
| GET | `/api/v1/sellers/me/products/` | Vendeur | EF-10 |

## 3. Cas de test

### 3.1 Comptes

| ID | Cas | Entrée | Attendu (code) | Obtenu |
|----|-----|--------|----------------|--------|
| TC-A01 | Inscription acheteur valide | téléphone `690000001`, mot de passe fort | 201, rôle `buyer`, téléphone stocké `+237690000001` | ❌ 404 attendu (ANO-02) |
| TC-A02 | Inscription vendeur sans `business_name` | `role: seller` | 400, erreur sur `business_name` | — |
| TC-A03 | Numéro en double | même téléphone deux fois | 400, erreur sur `phone` | — |
| TC-A04 | Numéro invalide | `12345`, `abcdefg`, vide | 400 « Numéro de téléphone invalide » | — |
| TC-A05 | Numéro avec espaces / préfixe | `+237 690 000 002` | 201, normalisé en `+237690000002` | — |
| TC-A06 | Mot de passe trop court | 7 caractères | 400 (min 8) | — |
| TC-A07 | Connexion valide | téléphone + mot de passe | 200, `access`, `refresh`, `user` | — |
| TC-A08 | Connexion mauvais mot de passe | | 401 | — |
| TC-A09 | Limitation de débit connexion | 11 tentatives en 1 min | 429 à la 11ᵉ (10/min) | — |
| TC-A10 | Limitation de débit inscription | 6 inscriptions en 1 h | 429 à la 6ᵉ (5/h) | — |
| TC-A11 | Rafraîchir le jeton | `refresh` valide | 200, nouveau `access` | — |
| TC-A12 | Déconnexion puis réutilisation du `refresh` | | 204, puis 401 au refresh (ENF-07) | — |
| TC-A13 | Profil sans jeton | `GET /users/me/` | 401 | — |
| TC-A14 | Modifier son rôle via PATCH | `{"role": "admin"}` | Champ ignoré (lecture seule), rôle inchangé | — |
| TC-A15 | Profil vendeur par un acheteur | `GET /sellers/me/` | 403 | — |
| TC-A16 | Profil public d'un vendeur non validé | `GET /sellers/{id}/` | 404 | — |

### 3.2 Catalogue

| ID | Cas | Entrée | Attendu (code) | Obtenu |
|----|-----|--------|----------------|--------|
| TC-C01 | Lister les catégories | | 200, triées par nom | — |
| TC-C02 | Lister les produits (visiteur) | | 200, paginé, seulement actifs et non masqués | — |
| TC-C03 | Recherche texte | `?search=tomate` | Résultats sur nom, description, localité | — |
| TC-C04 | Filtres | `?category=...&price_min=500&price_max=2000&in_stock=true` | Seuls les produits correspondants | — |
| TC-C05 | Tri | `?ordering=price` puis `-price` | Ordre croissant puis décroissant | — |
| TC-C06 | Publier un produit (vendeur validé) | données valides | 201 | — |
| TC-C07 | Publier par un acheteur | | 403 | — |
| TC-C08 | Publier par un vendeur en attente de validation | | 403 | — |
| TC-C09 | Prix nul ou négatif | `price: 0` | 400 « supérieur à 0 » | — |
| TC-C10 | Nom trop court | `name: "ab"` | 400 (min 3 caractères) | — |
| TC-C11 | Date de fin passée | `available_until: 2020-01-01` | 400 | — |
| TC-C12 | Catégorie désactivée | | 400 | — |
| TC-C13 | Modifier le produit d'un autre vendeur | PATCH | 403 | — |
| TC-C14 | Supprimer un produit | DELETE | 204, produit désactivé (pas supprimé), absent du catalogue | — |
| TC-C15 | Photo trop lourde | image > 5 Mo | 400 « ne doit pas dépasser 5 Mo » | — |
| TC-C16 | Mauvais type de fichier | `.gif` ou `.pdf` | 400 « Formats acceptés : JPEG, PNG, WebP » | — |
| TC-C17 | 6ᵉ photo sur un produit | | Exigence : 400 (max 5, EF-09). Code : 201, aucune limite | ❌ ANO-05 |
| TC-C18 | Retirer une photo sans paramètre | `DELETE .../images/` | 400 « Paramètre image obligatoire » | — |
| TC-C19 | Fiche d'un produit masqué (visiteur) | | 404 | — |

## 4. Tests exploratoires — points à vérifier

- **Paramètre `image` non numérique** : `DELETE /products/1/images/?image=abc` fait `int("abc")` dans la vue → risque d'**erreur 500** au lieu de 400. À confirmer en exécution.
- **Produit expiré** (EF-14) : le champ `is_available` passe bien à `false`, mais le filtre `in_stock` ne tient pas compte de `available_until` et le produit reste listé dans le catalogue. Vérifier avec le front que le bouton d'achat est bien masqué.
- **Recherche avec caractères spéciaux** (`%`, `'`, `<script>`) : vérifier l'absence d'erreur et d'injection (ENF-08).
- **Pagination** : vérifier 20 éléments par page par défaut (ENF-04).

## 5. Anomalies ouvertes

| ID | Titre | Gravité |
|----|-------|:-------:|
| ANO-01 | La suite de tests ne se lance plus (`INSTALLED_APPS`) | Bloquante |
| ANO-02 | Routes `/api/v1/auth/...` non branchées (404) | Bloquante |
| ANO-03 | `api_v1_patterns` mort, route `schema` en double | Mineure |
| ANO-04 | Clé secrète Django par défaut | Moyenne |
| ANO-05 | Pas de limite de 5 photos ni de redimensionnement | Moyenne |

Détails et corrections proposées : [anomalies.md](anomalies.md).

## 6. Bilan

- **Cas identifiés** : 35 (16 comptes, 19 catalogue) + 4 pistes exploratoires.
- **Exécutés** : 0 en manuel (environnement de test indisponible côté QA) ; suite automatisée bloquée (ANO-01).
- **Verdict** : ❌ **Sprint 1 non validable en l'état** sur `develop` : l'inscription et la connexion sont inaccessibles (ANO-02). Les anomalies ANO-01 et ANO-02 doivent être corrigées avant la recette.
- **Prochaine étape** : après correction, exécuter la collection Postman et remplir la colonne « Obtenu ».
