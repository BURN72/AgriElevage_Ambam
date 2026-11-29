# 📐 Plan de tests — AgriElevage Ambam (S0-13)

**Responsable** : MENGUE MBIAM Eliance (QA) · **Appui** : BOUHGA NJAMPOU Hermann (QA)
**Version** : 1.0 · **Date** : 29/11/2026
**Références** : [Requirements](../04-requirements.md), [Cahier des charges](../01-cahier-des-charges.md), [Architecture](../03-architecture.md), Definition of Done

---

## 1. Objectif

Vérifier que la plateforme respecte les exigences fonctionnelles (EF-01 à EF-42) et non fonctionnelles (ENF-01 à ENF-31), détecter les anomalies le plus tôt possible et fournir, à chaque Sprint Review, un rapport permettant au Product Owner et au représentant client de valider ou non le sprint.

## 2. Périmètre

| Sprint | Inclus | Exigences |
|--------|--------|-----------|
| Sprint 1 | Comptes, authentification JWT, profils, catalogue, photos, recherche et filtres | EF-01 à EF-14 |
| Sprint 2 | Tableau de bord vendeur, administration et modération, PWA, sécurité, performance | EF-15 à EF-24, ENF-01 à ENF-12 |
| Sprint 3 | Panier, commandes, paiement Mobile Money (CamPay), livraison, notifications, avis | EF-25 à EF-42 |
| Pilote | Usage réel par des producteurs et acheteurs d'Ambam | Retours utilisateurs |

**Hors périmètre** : tests de l'infrastructure de l'hébergeur (Render, Cloudinary), tests des services du prestataire de paiement lui-même (seule notre intégration est testée), tests sur iOS natif.

## 3. Niveaux et types de tests

| Niveau / type | Ce qui est vérifié | Outil | Qui | Quand |
|---------------|--------------------|-------|-----|-------|
| Tests unitaires et d'intégration back-end | Services, sérialiseurs, permissions, vues | pytest, pytest-django, factory_boy | Développeurs back | À chaque PR (CI) |
| Tests unitaires front-end | Composants, formulaires | Vitest | Développeurs front | À chaque PR (CI) |
| Tests API | Contrats des endpoints, codes HTTP, format d'erreur, droits | Postman / Swagger UI (`/api/docs/`) | Hermann | Chaque sprint |
| Tests exploratoires | Cas limites, saisies inattendues, parcours non prévus | Postman, navigateur | Hermann | Chaque sprint |
| Tests fonctionnels et d'interface | Parcours utilisateurs à l'écran | Navigateur (mobile et ordinateur) | Eliance, appui Hermann | Sprints 2 et 3 |
| Tests d'accessibilité | Contraste, tailles, lecture sur mobile | Lighthouse, outils du navigateur | Eliance, appui Loana | Sprint 2 |
| Tests de sécurité | Bonnes pratiques OWASP Top 10 | Revue de code, Postman | Laura, appui Hermann | Sprint 2 |
| Tests de performance et de charge | Temps de réponse (ENF-02), tenue en charge | k6 | Hermann | Sprints 2 et 3 |
| Tests de paiement | Intégration CamPay en bac à sable, webhooks | Postman, sandbox CamPay | Hermann, appui Laura | Sprint 3 |
| Tests de non-régression | Les fonctionnalités déjà livrées marchent toujours | CI (pytest) + collection Postman | Hermann | Chaque sprint |
| Tests de bout en bout | Inscription → publication → commande → paiement | Navigateur | Eliance, appui Hermann | Sprint 3 |
| Recette | Conformité aux besoins métier | Cas de recette | Donald (client) | Fin de chaque sprint |

## 4. Environnements

| Environnement | Usage | Base de données |
|---------------|-------|-----------------|
| Local | Développement, tests unitaires | SQLite (tests) ou PostgreSQL |
| CI (GitHub Actions) | Exécution automatique de pytest et Vitest sur chaque push et PR | SQLite |
| Test (déployé par Gildas) | Tests API, exploratoires, charge, paiement sandbox, recette | PostgreSQL |
| Production | Pilote ; **aucun test de charge ni test destructif** | PostgreSQL |

## 5. Jeux de données

- Comptes de test : 1 administrateur, 2 vendeurs validés, 1 vendeur en attente, 1 vendeur suspendu, 2 acheteurs.
- Catalogue : au moins 2 catégories « agriculture » et 1 « élevage », 20 produits (dont 1 hors stock, 1 expiré, 1 masqué).
- Sprint 2 : ventes simulées pour le tableau de bord (les commandes n'arrivent qu'au Sprint 3).
- Paiement : numéros de test fournis par CamPay sandbox. **Aucune donnée réelle de paiement.**

## 6. Critères d'entrée et de sortie

**Critères d'entrée** (pour commencer les tests d'un sprint)
- Les fonctionnalités sont fusionnées dans `develop`.
- La CI est verte.
- L'environnement de test est déployé et accessible.

**Critères de sortie** (pour valider un sprint)
- 100 % des cas de test des exigences **M** (Must) exécutés.
- Aucune anomalie **bloquante** ou **majeure** ouverte.
- CI verte sur `develop`.
- Rapport de tests du sprint publié dans `docs/tests/`.
- PV de recette signé par le représentant client.

## 7. Gestion des anomalies

Chaque anomalie est ouverte en **Issue GitHub** contenant : étapes de reproduction, résultat attendu, résultat obtenu, capture ou extrait de log, exigence concernée, gravité.

| Gravité | Définition | Délai de correction visé |
|---------|------------|--------------------------|
| Bloquante | Empêche un parcours principal ou les tests (ex. connexion impossible, CI rouge) | Avant la fin du sprint, en priorité |
| Majeure | Fonctionnalité Must incorrecte, contournement possible | Dans le sprint |
| Moyenne | Fonctionnalité Should incorrecte, faille de sécurité sans exploitation directe | Sprint suivant au plus tard |
| Mineure | Défaut d'affichage, texte, code mort | Quand le temps le permet |

**Cycle de vie** : Ouverte → En cours (développeur assigné) → Corrigée (PR liée) → Vérifiée par la QA → Fermée. Une anomalie n'est fermée que par la QA après re-test.

## 8. Livrables QA

| Livrable | Fichier | Tâche |
|----------|---------|-------|
| Plan de tests | `docs/tests/plan-de-tests.md` | S0-13 |
| Cas de test comptes et catalogue | `docs/tests/` | S1-15 |
| Rapport de tests API Sprint 1 + collection Postman | `rapport-tests-sprint1.md`, `agrielevage.postman_collection.json` | S1-16 |
| Revue de sécurité OWASP | `revue-securite-owasp.md` | S2-11 |
| Rapport de non-régression | `rapport-non-regression.md` | S2-15 |
| Rapport de paiement et de charge | `rapport-tests-sprint3.md` | S3-14, S3-16 |
| Rapport final de tests | `docs/tests/` | S3-15 |
| Suivi des anomalies | Issues GitHub + `anomalies.md` | T-05 |

## 9. Risques liés aux tests

| Risque | Impact | Mitigation |
|--------|--------|------------|
| Environnement de test indisponible | Tests API et charge impossibles | Tests statiques (revue de code) + CI en attendant |
| Merge qui casse la configuration (déjà arrivé : PR #19) | Régression sur tout le projet | CI obligatoirement verte avant tout merge vers `develop` |
| Accès CamPay sandbox tardif | Tests de paiement reportés | Demander les clés dès le début du Sprint 3 |
| Connexion Internet instable à Ambam | Tests lents ou faussés | Mesures de performance faites depuis l'environnement de test, pas en local |
| Fonctionnalités livrées en fin de sprint | Pas le temps de tester | Livraison des fonctionnalités au plus tard 2 jours avant la Sprint Review |
