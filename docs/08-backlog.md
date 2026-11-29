# 📦 Product backlog initial

**Tâche** : S0-01 · **Responsable** : Gildas · **Appui** : Souop  
**Statut** : backlog priorisé pour les sprints 1 à 3 et le pilote  
**Sources** : [01-cahier-des-charges.md](01-cahier-des-charges.md), [04-requirements.md](04-requirements.md), [05-repartition-des-taches.md](05-repartition-des-taches.md)

Ce document est le **product backlog** du projet. Les exigences détaillées restent dans `04-requirements.md`. Les tâches d’implémentation restent dans `05-repartition-des-taches.md` et `docs/taches/`.

---

## 1. Vision produit

Permettre aux producteurs et éleveurs d’Ambam de **vendre directement** leurs produits, et aux acheteurs locaux de **commander et payer simplement** (Mobile Money ou à la livraison), depuis un smartphone d’entrée de gamme, même avec une connexion faible.

**Indicateurs de succès du pilote** (cahier des charges) :

- 15 vendeurs inscrits et validés ;
- 30 produits publiés ;
- 20 commandes passées ;
- paiement Mobile Money fonctionnel de bout en bout ;
- retours terrain collectés et analysés.

---

## 2. Personas (rappel)

| Persona | Besoin principal |
|---------|------------------|
| **Pascal Ondoua** (vendeur) | Publier, gérer le stock, trouver des acheteurs fiables, suivre les ventes |
| **Chantal Mballa** (acheteuse) | Voir prix et photos, commander depuis le téléphone, payer par Mobile Money, être prévenue |
| **Administrateur** | Valider les vendeurs, modérer les annonces, traiter les signalements |

Détail : [01-cahier-des-charges.md](01-cahier-des-charges.md) §4.

---

## 3. Épopées et user stories

Priorité MoSCoW : **M** Must · **S** Should · **C** Could.

### Épopée E1 — Comptes et confiance (Sprint 1)

| ID | User story | Priorité | Exigences | Tâches |
|----|------------|:--------:|-----------|--------|
| US-01 | En tant que visiteur, je veux créer un compte avec mon téléphone pour accéder à la plateforme | M | EF-01 | S1-01, S1-10 |
| US-02 | En tant qu’utilisateur, je veux me connecter et me déconnecter pour protéger mon compte | M | EF-02 | S1-01, S1-10 |
| US-03 | En tant qu’utilisateur, je veux consulter et modifier mon profil pour garder mes infos à jour | M | EF-04 | S1-02, S1-09 |
| US-04 | En tant que vendeur, je veux renseigner mon exploitation pour être validé avant de publier | M | EF-05 | S1-02, S1-09 |
| US-05 | En tant qu’utilisateur, je veux que les accès respectent mon rôle pour éviter les abus | M | EF-06 | S1-03 |

### Épopée E2 — Catalogue (Sprint 1)

| ID | User story | Priorité | Exigences | Tâches |
|----|------------|:--------:|-----------|--------|
| US-06 | En tant que vendeur validé, je veux publier un produit avec photos pour le rendre visible | M | EF-07 à EF-10 | S1-04, S1-12 |
| US-07 | En tant que visiteur, je veux parcourir, chercher et filtrer le catalogue pour trouver un produit | M | EF-11 à EF-13 | S1-05, S1-11 |
| US-08 | En tant que visiteur, je veux voir la fiche produit et le profil public du vendeur pour décider d’acheter | M | EF-13 | S1-11 |
| US-09 | En tant qu’acheteur, je veux que les produits épuisés ou périmés ne soient plus proposés | S | EF-14 | S1-04, S1-05 |

### Épopée E3 — Tableau de bord et administration (Sprint 2)

| ID | User story | Priorité | Exigences | Tâches |
|----|------------|:--------:|-----------|--------|
| US-10 | En tant que vendeur, je veux voir un résumé de mon activité pour suivre mes ventes | M | EF-15, EF-16 | S2-01, S2-07, S2-08 |
| US-11 | En tant que vendeur, je veux être alerté en stock bas pour réapprovisionner à temps | S | EF-17 | S2-02 |
| US-12 | En tant que vendeur, je veux exporter mes ventes pour garder une trace | C | EF-18 | S2-03 |
| US-13 | En tant qu’administrateur, je veux valider ou suspendre un vendeur pour sécuriser la plateforme | M | EF-19, EF-20 | S2-04, S2-09 |
| US-14 | En tant qu’utilisateur, je veux signaler une annonce ; en tant qu’admin, je veux la traiter | S | EF-21 à EF-23 | S2-05, S2-06, S2-09 |
| US-15 | En tant qu’utilisateur, je veux installer l’application et consulter des pages hors ligne | S | EF-24 | S2-10 |

### Épopée E4 — Commande et paiement (Sprint 3)

| ID | User story | Priorité | Exigences | Tâches |
|----|------------|:--------:|-----------|--------|
| US-16 | En tant qu’acheteur, je veux gérer un panier et passer commande (une commande par vendeur) | M | EF-25 à EF-27 | S3-01, S3-09 |
| US-17 | En tant qu’acheteur ou vendeur, je veux suivre le statut de la commande jusqu’à la livraison | M | EF-28, EF-29, EF-31 | S3-02, S3-10 |
| US-18 | En tant qu’acheteur, je veux choisir retrait ou livraison avec frais clairs | S | EF-30 | S3-03, S3-09 |
| US-19 | En tant qu’acheteur, je veux payer par Mobile Money ou à la livraison | M | EF-33 à EF-36 | S3-06, S3-07, S3-09 |
| US-20 | En tant qu’utilisateur, je veux être notifié des événements clés (in-app / SMS) | S | EF-39, EF-40 | S3-08, S3-10 |
| US-21 | En tant qu’acheteur, je veux noter le vendeur après livraison | S | EF-41 | S3-05, S3-11 |
| US-22 | En tant qu’acheteur ou vendeur, je veux télécharger un reçu PDF | C | EF-32 | S3-04 |
| US-23 | En tant que visiteur, je veux consulter des prix de marché de référence | C | EF-42 | S3-13 |

---

## 4. Ordre de priorité (ordre de réalisation)

1. **Must Sprint 1** : US-01 à US-08 (comptes + catalogue).
2. **Must Sprint 2** : US-10, US-13 (+ qualité / sécurité S2-11 à S2-15).
3. **Should Sprint 2** : US-11, US-14, US-15.
4. **Must Sprint 3** : US-16, US-17, US-19.
5. **Should Sprint 3** : US-18, US-20, US-21.
6. **Could** (si le temps le permet) : US-12, US-22, US-23.
7. **Pilote** : formation, support, corrections, bilan (P-01 à P-07).

---

## 5. Définition de prêt (Ready) et de terminé (Done)

Une story est **Ready** lorsque :

- l’exigence EF/ENF associée est claire ;
- le responsable et l’appui sont connus ;
- les dépendances API / UI sont identifiées.

Une story est **Done** lorsque les critères de [CONTRIBUTING.md](../CONTRIBUTING.md) sont remplis (revue, tests, QA, déploiement test, validation client, doc à jour).

---

## 6. Suivi opérationnel

| Outil | Usage |
|-------|--------|
| Ce fichier (`08-backlog.md`) | Backlog produit versionné |
| [05-repartition-des-taches.md](05-repartition-des-taches.md) | Découpage par sprint |
| `docs/taches/<membre>.md` | Checklist personnelle |
| GitHub Projects (Kanban) | Suivi quotidien (T-01) |

Mettre à jour ce backlog après chaque Sprint Planning (T-01 / T-06).
