# Rapport de revue de sécurité — Sprint 2 (S2-11)

**Auteure :** Laura Nzemkam · **Date :** 29/11/2026 · **Périmètre :** back-end Django (API `/api/v1/`)
**Références :** OWASP Top 10, exigences ENF-05 à ENF-12 (`docs/04-requirements.md`), règles de `AGENTS.md`.

## 1. Méthode

Revue statique du code + vérification automatique par la suite de tests (138 tests verts).
Points contrôlés : authentification/permissions, validation des entrées, injection, stock/paiement,
limitation de débit, secrets, journalisation, fichiers uploadés.

## 2. Constats conformes ✅

| Point | Exigence | Preuve |
|-------|----------|--------|
| Format d'erreur uniforme, sans fuite de stacktrace | ENF-05 | `apps/common/exceptions.py`, tests `test_exceptions.py` |
| Permissions par rôle et par propriétaire testées | ENF-06 | `IsAdmin`, `IsApprovedSeller`, `IsOwner` + 14 tests `test_permissions.py` |
| Limitation de débit login/register/anonyme | ENF-07 | throttles `ScopedRateThrottle` dans `settings/base.py` (seuils relevés uniquement en test) |
| Mots de passe hachés (PBKDF2), jamais journalisés | ENF-08 | `test_auth.py` vérifie `check_password` et `password != clair` |
| Upload images : type MIME + taille ≤ 5 Mo contrôlés | ENF-09 | `test_images.py` (rejet texte et fichier > 5 Mo) |
| Aucun secret commité (`.env` hors dépôt), aucun SQL brut (ORM partout) | ENF-10 | vérifié : aucun `.env`, aucune concaténation SQL |
| Pas de données personnelles ni de jetons dans les logs | ENF-11 | aucun `print`/`logger` de jeton dans le code revu |
| Webhooks/paiements : non concernés au Sprint 2 (paiement S3) | ENF-12 | à revérifier à la livraison de `apps/payments` (signature + idempotence) |

## 3. Findings

### F1 — Marqueurs de conflit commités (résolu) — *moyen*
Le merge `e76d014` avait été validé **avec des marqueurs de conflit** dans 4 fichiers
(`config/urls.py`, `config/settings/base.py`, `common/exceptions.py`, son test) → projet non démarrable.
**Corrigé** par `301560b`. **Recommandation :** activer un test CI qui échoue sur `^<<<<<<< ` avant tout merge.

### F2 — Code mort : `apps/accounts/validators.py` — *faible*
Doublon non importé de `services.normalize_phone` (regex différente, incohérente).
**Recommandation :** supprimer le fichier (risque de futures validations divergentes).

### F3 — Code mort : `apps/accounts/permissions.py` — *faible*
Re-export `IsSeller` « pour compatibilité » alors qu'aucun module ne l'importe.
**Recommandation :** supprimer.

### F4 — `accounts/views.py:67` : `except Exception` trop large sur le logout — *faible*
Toute exception devient « Jeton invalide » ; acceptable mais pourrait masquer une erreur inattendue.
**Recommandation :** capturer uniquement `TokenError` (simplejwt).

### F5 — Débit de connexion non testé en conditions réelles — *à suivre*
Les seuils de throttle sont couverts par unité, mais pas de test de montée en charge.
**Recommandation :** test manuel en bac à sable avant la mise en production.

## 4. Points à surveiller au Sprint 3

- **Paiement (ENF-12)** : vérification obligatoire de la signature du webhook et idempotence — test de double webhook requis.
- **Transitions de statut de commande** : refus de toute transition hors schéma (règle métier 4).
- **Stock atomique** : décrément dans `transaction.atomic()` + restitution à l'annulation.

## 5. Conclusion

Aucune faille bloquante OWASP (A01–A10) détectée sur le périmètre Sprint 2. Deux findings « code mort »
(F2, F3) à supprimer, un fix de process (F1) déjà appliqué. Revue à refaire sur `apps/payments` au Sprint 3.
