# 🔐 Revue de sécurité OWASP Top 10 — contribution QA (S2-11)

**Responsable** : NZEMKAM F. Laura S. (Lead Developer) · **Appui** : BOUHGA NJAMPOU Hermann (QA)
**Date** : 29/11/2026 · **Version analysée** : branche `develop`, commit `3d4726e`
**Méthode** : revue statique du code back-end (`backend/config/`, `apps/accounts`, `apps/catalog`, `apps/common`). Aucun test d'intrusion réalisé.

Légende : ✅ conforme · ⚠️ à améliorer · ❌ non conforme · ⏳ non vérifiable (code absent)

---

## 1. Synthèse

| Catégorie OWASP 2021 | Verdict | Points clés |
|----------------------|:-------:|-------------|
| A01 Contrôle d'accès défaillant | ✅ | Routes protégées par défaut, permissions par rôle et propriétaire |
| A02 Défaillances cryptographiques | ⚠️ | Mots de passe hachés ; clé secrète par défaut dans le code |
| A03 Injection | ✅ | ORM Django, aucune requête SQL brute |
| A04 Conception non sécurisée | ⚠️ | Limite de 5 photos absente ; paiement non conçu |
| A05 Mauvaise configuration | ⚠️ | Base SQLite et stockage local par défaut en production ; Swagger public |
| A06 Composants vulnérables | ⏳ | À vérifier avec `pip-audit` |
| A07 Authentification défaillante | ✅ / ⚠️ | JWT court + liste noire ; énumération des numéros possible |
| A08 Intégrité des données | ⏳ | Webhooks de paiement non implémentés |
| A09 Journalisation et surveillance | ⚠️ | Logs console seulement, pas de journal de sécurité |
| A10 SSRF | ✅ | Aucun appel sortant vers une URL fournie par l'utilisateur |

## 2. Détail des vérifications

### A01 — Contrôle d'accès

| Vérification | Constat | Verdict |
|--------------|---------|:-------:|
| Accès par défaut | `DEFAULT_PERMISSION_CLASSES = IsAuthenticated` ; les routes publiques déclarent `AllowAny` explicitement | ✅ |
| Publication réservée aux vendeurs validés | `IsApprovedSeller` vérifie rôle + profil validé | ✅ |
| Modification par le propriétaire uniquement | `IsOwner` sur `PATCH/DELETE /products/{id}/` ; contrôle du propriétaire dans `ProductImagesView` | ✅ |
| Élévation de rôle via le profil | `role` et `phone` en lecture seule dans `ProfileSerializer` | ✅ |
| Statut vendeur auto-validé | `status` et `validated_at` en lecture seule dans `SellerProfileSerializer` | ✅ |
| Produits masqués ou inactifs | Invisibles au public ; visibles seulement par leur propriétaire | ✅ |

### A02 — Cryptographie et secrets

| Vérification | Constat | Verdict |
|--------------|---------|:-------:|
| Hachage des mots de passe | Hachage Django par défaut (PBKDF2) ; vérifié par `test_auth.py` | ✅ |
| Secrets hors du dépôt | `.env` non suivi par Git, `.env.example` sans valeurs | ✅ |
| Clé secrète | `SECRET_KEY` a une valeur par défaut connue dans `base.py` → si la variable manque en production, les jetons JWT sont falsifiables | ❌ **ANO-04** |
| HTTPS | `prod.py` : HSTS 1 an, cookies `Secure`, `SECURE_PROXY_SSL_HEADER` | ✅ |
| Redirection HTTP → HTTPS | `SECURE_SSL_REDIRECT` absent (Render redirige peut-être déjà : à confirmer) | ⚠️ |

### A03 — Injection

| Vérification | Constat | Verdict |
|--------------|---------|:-------:|
| SQL | Uniquement l'ORM ; recherche via `SearchFilter` (requêtes paramétrées) | ✅ |
| XSS | API JSON uniquement ; l'échappement est à vérifier côté front (React échappe par défaut) | ✅ |
| Validation des entrées | Téléphone par expression régulière, prix > 0, nom ≥ 3, quantité ≥ 0, date non passée | ✅ |

### A04 — Conception

| Vérification | Constat | Verdict |
|--------------|---------|:-------:|
| Upload de photos | Taille ≤ 5 Mo, types JPEG/PNG/WebP, contenu vérifié par Pillow (`ImageField`) | ✅ |
| Nombre de photos | Aucune limite → un vendeur peut saturer le stockage | ❌ **ANO-05** |
| Paramètre `image` non numérique | `int(image_id)` sans contrôle → erreur 500 probable | ⚠️ |
| Suppression de produit | Désactivation (pas de suppression physique) : historique conservé | ✅ |

### A05 — Configuration

| Vérification | Constat | Verdict |
|--------------|---------|:-------:|
| `DEBUG` | `False` par défaut, `False` forcé en production | ✅ |
| Base de données par défaut | Si `DATABASE_URL` manque, retour silencieux à SQLite, y compris en production → perte de données sur Render | ⚠️ |
| Stockage des images | `FileSystemStorage` en production alors que `CLOUDINARY_URL` est prévu → images perdues à chaque redéploiement sur Render | ⚠️ |
| CORS | Origines explicitement listées (pas de `*`) | ✅ |
| Documentation Swagger | `/api/docs/` et `/api/schema/` publics en production → donne la carte de l'API | ⚠️ |
| Interface d'administration | `/admin/` à l'adresse par défaut | ⚠️ mineur |
| Format d'erreur | Gestionnaire uniforme, pas de trace technique renvoyée | ✅ |

### A07 — Authentification

| Vérification | Constat | Verdict |
|--------------|---------|:-------:|
| Durée des jetons | Accès 15 min, rafraîchissement 7 jours (ENF-07) | ✅ |
| Déconnexion | Le jeton de rafraîchissement est mis en liste noire | ✅ |
| Rotation | `ROTATE_REFRESH_TOKENS` + `BLACKLIST_AFTER_ROTATION` | ✅ |
| Force brute | Connexion limitée à 10/min, inscription à 5/heure (ENF-09) | ✅ |
| Robustesse du mot de passe | 4 validateurs Django (longueur, mots courants, numérique, similarité) | ✅ |
| Énumération des comptes | L'inscription répond « Un compte existe déjà avec ce numéro » → permet de savoir si un numéro est inscrit | ⚠️ (compromis UX acceptable, à décider en équipe) |
| Routes d'authentification | Non branchées actuellement | ❌ **ANO-02** (fonctionnel) |

### A08, A09, A06, A10

| Vérification | Constat | Verdict |
|--------------|---------|:-------:|
| A08 Webhooks CamPay (signature, revérification, idempotence) | Module `payments` vide | ⏳ (scénarios TP-05, TP-06 dans `rapport-tests-sprint3.md`) |
| A09 Journalisation | Logs console niveau INFO ; pas de trace des échecs de connexion ni des actions admin (journal d'audit prévu au Sprint 2) | ⚠️ |
| A06 Dépendances | Non analysées | ⏳ Lancer `pip-audit -r backend/requirements.txt` et `npm audit` dans `frontend/` |
| A10 SSRF | Aucune URL utilisateur appelée par le serveur | ✅ |

## 3. Recommandations (par priorité)

| # | Recommandation | Gravité | Réf. |
|---|----------------|:-------:|------|
| 1 | Retirer la valeur par défaut de `SECRET_KEY` hors développement | Moyenne | ANO-04 |
| 2 | Limiter à 5 photos par produit | Moyenne | ANO-05 |
| 3 | En production, exiger `DATABASE_URL` (pas de repli SQLite) et utiliser Cloudinary pour les images | Moyenne | A05 |
| 4 | Contrôler que le paramètre `image` est un entier (400 au lieu de 500) | Mineure | A04 |
| 5 | Ajouter `SECURE_SSL_REDIRECT = True` en production (si Render ne le fait pas) | Mineure | A02 |
| 6 | Réserver `/api/docs/` aux environnements de dev et de test | Mineure | A05 |
| 7 | Journaliser les échecs de connexion et les actions d'administration | Mineure | A09 |
| 8 | Ajouter `pip-audit` et `npm audit` à la CI | Mineure | A06 |
| 9 | Concevoir le webhook CamPay avec signature, revérification et idempotence dès le départ | Haute (Sprint 3) | A08 |

## 4. Conclusion

Les bases sont **solides** : accès protégé par défaut, permissions par rôle et propriétaire, JWT bien configuré, limitation de débit, validation des uploads. Les points à corriger concernent surtout la **configuration de production** (clé secrète, base et stockage par défaut) et deux règles métier manquantes. La sécurité du **paiement** reste à vérifier quand le module existera.
