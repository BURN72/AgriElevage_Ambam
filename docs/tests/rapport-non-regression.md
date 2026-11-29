# 🔁 Rapport de non-régression — Sprint 1 (S2-15)

**Responsable** : BOUHGA NJAMPOU Hermann (QA) · **Appui** : MENGUE MBIAM Eliance
**Date** : 29/11/2026 · **Version testée** : branche `develop`, commit `3d4726e` (merge PR #19)
**Référence (avant)** : commit `546c67c` (merge PR #17)

---

## 1. Objectif

Vérifier que les fonctionnalités du Sprint 1 (comptes, catalogue) fonctionnent toujours après les développements du Sprint 2 (tableau de bord, notifications).

## 2. Exécution de la suite automatisée (GitHub Actions)

**Workflow** : CI · **Job** : backend · **Commande** : `pytest`

```
ERROR apps/dashboard/tests/test_dashboard_api.py - RuntimeError: Model class
apps.notifications.models.Notification doesn't declare an explicit app_label and
isn't in an application in INSTALLED_APPS.
ERROR apps/notifications/tests/test_notifications_api.py - RuntimeError: (idem)
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
2 errors in 0.26s
Error: Process completed with exit code 1.
```

| Indicateur | Valeur |
|------------|--------|
| Tests collectés | interrompu (2 erreurs de collecte) |
| Tests exécutés | 0 |
| Tests réussis | 0 |
| Statut CI | ❌ Échec |

## 3. Analyse de la régression

Comparaison `546c67c` (avant) → `3d4726e` (après), fichiers de configuration :

| Élément | Avant | Après | Impact |
|---------|-------|-------|--------|
| `INSTALLED_APPS` | 10 applications locales | 3 (`common`, `accounts`, `catalog`) | Tests `dashboard` et `notifications` impossibles à charger → toute la suite s'arrête (ANO-01) |
| Routes `auth/...` | dans `apps/accounts/urls.py` | déplacées dans `urls_auth.py`, jamais incluses | Inscription, connexion, refresh et déconnexion en 404 (ANO-02) |
| Noms de routes du profil | `users-me`, `sellers-me`, `sellers-detail` | `me`, `seller-me`, `seller-public` | À vérifier : tout appel `reverse()` ou lien front-end utilisant les anciens noms casse |

**Origine** : merge `29597ee` « Merge branch 'develop' into laura » — la résolution de conflit a gardé l'ancienne version de `config/urls.py` et une version réduite de `settings/base.py`.

## 4. Fonctionnalités du Sprint 1 impactées

| Fonctionnalité | Exigence | Statut |
|----------------|----------|:------:|
| Inscription | EF-01 | ❌ Régression (ANO-02) |
| Connexion / déconnexion / refresh | EF-02 | ❌ Régression (ANO-02) |
| Profil utilisateur et vendeur | EF-04, EF-05 | ⚠️ Routes présentes, non vérifiées (suite bloquée) |
| Catalogue, filtres, photos | EF-07 à EF-13 | ⚠️ Routes présentes, non vérifiées (suite bloquée) |
| Tableau de bord, notifications (Sprint 2) | — | ❌ Modèles non chargés (ANO-01) |

## 5. Tests de performance

Cible ENF-02 : lectures courantes de l'API **< 500 ms au 95ᵉ centile**.

| Endpoint | Cible p95 | Mesuré |
|----------|:---------:|:------:|
| `GET /api/v1/products/` | < 500 ms | Non mesuré |
| `GET /api/v1/products/{id}/` | < 500 ms | Non mesuré |
| `GET /api/v1/categories/` | < 500 ms | Non mesuré |

> Non exécutés : la suite étant bloquée et l'environnement de test indisponible côté QA, les mesures sont reportées après correction de ANO-01 et ANO-02 (outil prévu : k6 ou le « Runner » de Postman).

## 6. Verdict et actions

**Verdict** : ❌ **Régression bloquante** sur `develop`.

| Action | Responsable | Priorité |
|--------|-------------|:--------:|
| Restaurer les applications dans `INSTALLED_APPS` | Laura (Lead Dev) | Haute |
| Inclure `apps.accounts.urls_auth` sous `api/v1/auth/` | Laura | Haute |
| Relancer la CI et mettre à jour ce rapport | Hermann (QA) | Haute |
| Exiger une CI verte avant tout merge vers `develop` (Definition of Done) | Gildas (Scrum Master) | Moyenne |
