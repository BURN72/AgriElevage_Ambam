# ⚠️ Registre des risques

**Tâche** : S0-06 · **Responsable** : Gildas · **Appui** : Nzemkam  
**Date** : novembre 2026 · **Revue** : à chaque Sprint Planning et en rétrospective

Ce registre complète le tableau résumé du [cahier des charges](01-cahier-des-charges.md) (§9) et les points externes du [registre des décisions](06-registre-des-decisions.md).

**Légende**

| Champ | Valeurs |
|-------|---------|
| Probabilité / Impact | Faible · Moyenne · Forte |
| Statut | Ouvert · En cours · Atténué · Clos |
| Sévérité | combinaison Probabilité × Impact (voir matrice) |

### Matrice de sévérité

| | Impact faible | Impact moyen | Impact fort |
|--|:-------------:|:------------:|:-----------:|
| **Prob. forte** | Moyenne | Haute | Critique |
| **Prob. moyenne** | Basse | Moyenne | Haute |
| **Prob. faible** | Basse | Basse | Moyenne |

---

## 1. Risques actifs

| ID | Risque | Prob. | Impact | Sévérité | Mitigation | Owner | Échéance | Statut | Indicateur |
|----|--------|:-----:|:------:|:--------:|------------|-------|----------|--------|------------|
| R-01 | Accès tardif ou refusé à l’API Mobile Money (CamPay production) | Moyenne | Fort | Haute | Développer sur bac à sable ; paiement à la livraison en repli ; interface `PaymentProvider` ; relancer la demande de compte (D-06) | Nzemkam | Avant Sprint 3 | En cours | Compte sandbox OK ; production : ⚠️ |
| R-02 | Sprint 3 trop chargé (commande + paiement + notifs) | Forte | Moyen | Haute | Marquer les Could ; prioriser MVP ; déplacer US-22/US-23 si besoin au Planning | Gildas | Chaque Planning S2/S3 | Ouvert | Burndown Sprint 3 |
| R-03 | Faible adoption par les producteurs | Moyenne | Fort | Haute | UI simple, formation, accompagnement pilote ; personas et parcours validés | Souop | Phase pilote | Ouvert | Nb vendeurs actifs |
| R-04 | Connexion internet insuffisante | Forte | Moyen | Haute | PWA, images légères, cache, messages clairs | Abba / Angue | Sprint 2 | En cours | PWA + ENF-01 |
| R-05 | Indisponibilité de membres (examens, imprévus) | Moyenne | Moyen | Moyenne | Binômes sur tâches critiques ; revue croisée ; Kanban à jour | Gildas | Continu | Ouvert | Tâches bloquées > 48 h |
| R-06 | Limites hébergement gratuit (veille Render, quotas Neon/Cloudinary) | Moyenne | Moyen | Moyenne | Message de chargement ; informer le pilote ; surveiller quotas ; offre payante d’entrée si besoin | Gildas | Avant pilote | Ouvert | Incidents veille / quota |
| R-07 | Failles de sécurité (auth, webhooks, secrets) | Faible | Fort | Moyenne | Revue OWASP S2-11 ; secrets hors dépôt ; tests permissions ; signature webhook | Nzemkam | Sprint 2 | Ouvert | Rapport S2-11 |
| R-08 | Dérive du périmètre | Moyenne | Moyen | Moyenne | Backlog priorisé ; changements uniquement en Sprint Planning ; Could reportés | Gildas / Souop | Continu | Ouvert | Stories hors sprint |
| R-09 | Approbation lente du nom d’expéditeur SMS (Orange) | Moyenne | Moyen | Moyenne | Demande dès Sprint 0 (D-09) ; repli notifications in-app + lien WhatsApp | Nzemkam | Avant Sprint 3 | En cours | Statut demande SMS |
| R-10 | Hébergement de données hors Cameroun (conformité D-18) | Moyenne | Fort | Haute | Vérifier autorisation / déclaration avant ouverture à de vrais utilisateurs | Souop / Gildas | Avant pilote | Ouvert | Décision D-18 |
| R-11 | Environnement de test absent ou instable | Forte | Moyen | Haute | Déployer S1-14 (Cloudflare Pages + Render + Neon test) ; documenter les URLs | Gildas | Sprint 1 | Ouvert | URL de test publique |
| R-12 | Qualité insuffisante (CI trop permissive, DoD non tenue) | Moyenne | Moyen | Moyenne | Durcir CI (lint, tests, build) ; ne fusionner que des PR DoD | Gildas / Nzemkam | Sprint 0–1 | En cours | CI rouge sur échec |

---

## 2. Plan de mitigation (actions immédiates)

| Priorité | Action | Responsable | Lié à |
|----------|--------|-------------|-------|
| 1 | Déployer l’environnement de test et publier les URLs | Gildas | R-11, S1-14 |
| 2 | Suivre CamPay production + nom d’expéditeur SMS | Nzemkam | R-01, R-09, S0-08 |
| 3 | Clarifier la conformité hébergement hors pays (D-18) | Souop | R-10 |
| 4 | Tenir le Kanban et lever les blocages sous 24–48 h | Gildas | R-05, R-08, T-01 |
| 5 | Revue OWASP et tests permissions au Sprint 2 | Nzemkam | R-07, S2-11 |

---

## 3. Escalade

1. Blocage technique > 24 h → Lead Developer (Laura) + Scrum Master.
2. Blocage métier / légal → Représentant client (Donald) + Product Owner (enseignant).
3. Risque critique ouvert en fin de sprint → présenté en Sprint Review et noté dans le compte rendu (T-02).

---

## 4. Historique des revues

| Date | Sprint | Décision |
|------|--------|----------|
| Nov. 2026 | Sprint 0 | Création du registre ; 12 risques ouverts/en cours |
