# 💳 Rapport de tests — Sprint 3 : paiement (S3-14) et charge (S3-16)

**Responsable** : BOUHGA NJAMPOU Hermann (QA) · **Appui** : NZEMKAM F. Laura S.
**Date** : 29/11/2026 · **Version analysée** : toutes les branches distantes (`main`, `develop`, `gildas`, `laura`, `stella`, `oumar`, `loana`, `hermann`)

---

## 1. Constat : fonctionnalités du Sprint 3 non implémentées

| Application | Contenu sur toutes les branches | Routes dans `config/urls.py` | Dans `INSTALLED_APPS` |
|-------------|--------------------------------|:----------------------------:|:---------------------:|
| `apps/orders` | `__init__.py`, `apps.py`, `tests/__init__.py` | ❌ | ❌ |
| `apps/payments` | `__init__.py`, `apps.py`, `tests/__init__.py` | ❌ | ❌ |
| `apps/deliveries` | idem (vide) | ❌ | ❌ |
| `apps/reviews` | idem (vide) | ❌ | ❌ |

Aucun modèle, aucune vue, aucun endpoint de panier, de commande ou de paiement n'existe. **Les tests S3-14 et S3-16 ne peuvent pas être exécutés.** Ce rapport fournit les scénarios prêts à l'emploi, à jouer dès que le code sera livré.

**Exigences non couvertes par le code** : EF-25 à EF-38 (panier, commandes, paiement), EF-41 (avis).

---

## 2. S3-14 — Tests de paiement (environnement bac à sable CamPay)

**Pré-requis** : compte CamPay **sandbox**, clés dans `.env` (jamais dans le dépôt, ENF-10), URL de webhook accessible (environnement de test ou tunnel type ngrok), numéros de test fournis par CamPay.

| ID | Scénario | Exigence | Résultat attendu | Statut |
|----|----------|----------|------------------|:------:|
| TP-01 | Paiement MTN MoMo réussi | EF-33 | Commande `en attente de paiement` → `confirmée` après webhook ; vendeur notifié | ⛔ Non testable |
| TP-02 | Paiement Orange Money réussi | EF-33 | Idem TP-01 | ⛔ Non testable |
| TP-03 | Paiement refusé (solde insuffisant / code faux) | EF-36 | Paiement `échoué`, commande non confirmée, stock restitué, nouvelle tentative possible | ⛔ Non testable |
| TP-04 | Paiement expiré (l'acheteur ne valide pas sur son téléphone) | EF-36 | Statut `expiré` après le délai, stock restitué | ⛔ Non testable |
| TP-05 | Webhook reçu deux fois (même transaction) | EF-35, ENF-21 | Traitement **idempotent** : une seule confirmation, pas de double décrément de stock | ⛔ Non testable |
| TP-06 | Webhook falsifié (signature absente ou fausse, ou statut « réussi » inventé) | EF-35 | Rejeté ; le statut est **revérifié auprès de CamPay** avant confirmation | ⛔ Non testable |
| TP-07 | Montant modifié côté client | ENF-08 | Le montant payé est recalculé côté serveur à partir de la commande | ⛔ Non testable |
| TP-08 | Paiement à la livraison | EF-34, C-03 | Commande confirmée par le vendeur sans paiement en ligne | ⛔ Non testable |
| TP-09 | Remboursement déclenché par l'administrateur | EF-37 | Statut `remboursé`, trace dans le journal d'audit | ⛔ Non testable |
| TP-10 | Commission calculée | EF-38 | Commission enregistrée pour chaque commande payée | ⛔ Non testable |
| TP-11 | Limitation de débit sur le paiement | ENF-09 | 429 au-delà du seuil | ⛔ Non testable |
| TP-12 | Données sensibles | ENF-11 | Aucun code secret ni donnée de carte en base ni dans les logs | ⛔ Non testable |

---

## 3. S3-16 — Tests de charge sur les parcours critiques

**Outil** : [k6](https://k6.io) · **Environnement** : environnement de test (jamais la production)
**Cibles** : ENF-02 (lectures < 500 ms au 95ᵉ centile), taux d'erreur < 1 %.

### 3.1 Parcours et profils de charge

| ID | Parcours | Exécutable aujourd'hui ? | Charge |
|----|----------|:------------------------:|--------|
| TC-L01 | Consulter le catalogue (liste + recherche + fiche produit) | ✅ Oui, après correction ANO-01/02 | Montée de 0 à 50 utilisateurs en 1 min, palier 3 min |
| TC-L02 | Connexion | ⚠️ Après correction ANO-02 (limité à 10/min par utilisateur, ENF-09) | 20 utilisateurs, numéros différents |
| TC-L03 | Panier → commande → paiement sandbox | ⛔ Non (code absent) | 10 utilisateurs simultanés |
| TC-L04 | Pic d'achats sur un même produit (stock limité) | ⛔ Non (code absent) | 30 commandes simultanées sur un stock de 10 → exactement 10 commandes acceptées |

### 3.2 Script k6 prêt pour TC-L01

Fichier à créer : `docs/tests/k6/catalogue.js`, puis lancer `k6 run docs/tests/k6/catalogue.js`.

```javascript
import http from "k6/http";
import { check, sleep } from "k6";

const BASE = __ENV.BASE_URL || "http://localhost:8000/api/v1";

export const options = {
  stages: [
    { duration: "1m", target: 50 },
    { duration: "3m", target: 50 },
    { duration: "30s", target: 0 },
  ],
  thresholds: {
    http_req_duration: ["p(95)<500"], // ENF-02
    http_req_failed: ["rate<0.01"],
  },
};

export default function () {
  const list = http.get(`${BASE}/products/`);
  check(list, { "liste 200": (r) => r.status === 200 });

  http.get(`${BASE}/products/?search=tomate&ordering=price`);
  http.get(`${BASE}/categories/`);

  const results = list.json("results") || [];
  if (results.length > 0) {
    const detail = http.get(`${BASE}/products/${results[0].id}/`);
    check(detail, { "fiche 200": (r) => r.status === 200 });
  }
  sleep(1);
}
```

### 3.3 Résultats

| Parcours | p95 mesuré | Taux d'erreur | Verdict |
|----------|:----------:|:-------------:|:-------:|
| TC-L01 | Non mesuré | — | ⏳ À exécuter |
| TC-L02 | Non mesuré | — | ⏳ À exécuter |
| TC-L03 | — | — | ⛔ Non testable |
| TC-L04 | — | — | ⛔ Non testable |

---

## 4. Verdict et actions

**Verdict** : ⛔ **Sprint 3 non testable** — le panier, les commandes et le paiement ne sont pas développés.

| Action | Responsable | Priorité |
|--------|-------------|:--------:|
| Implémenter `orders` et `payments` (tâches S3 back-end) | Stella, Laura | Haute |
| Fournir les clés CamPay sandbox et l'URL de webhook de test | Laura, Gildas | Haute |
| Exécuter TC-L01 dès la correction de ANO-01 et ANO-02 | Hermann | Moyenne |
| Jouer TP-01 à TP-12 et TC-L03/L04 dès la livraison du code | Hermann | Haute |
