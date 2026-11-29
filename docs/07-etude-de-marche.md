# 📊 Étude de marché — AgriElevage Ambam

**Tâche** : S0-02 · **Responsable** : Souop · **Appui** : Gildas  
**Statut** : dossier structuré (concurrents vérifiés + personas) · **Terrain** : à compléter / valider par le représentant client

---

## 1. Objectif de l’étude

Comprendre le marché local d’Ambam pour positionner une plateforme de **vente directe** de produits agricoles et d’élevage, utilisable sur smartphone, avec paiement Mobile Money.

Questions à trancher :

1. Qui vend déjà en ligne ou via WhatsApp, et à quel prix ?
2. Qu’est-ce qui freine les producteurs (confiance, livraison, numérique) ?
3. Qu’attendent les acheteurs (restaurant, ménage, commerçant) ?

---

## 2. Personas (issus du cahier des charges)

### 2.1 Vendeur — Pascal Ondoua, 38 ans

- Activité : 3 ha (cacao, plantain, manioc), 40 poules, 10 porcs.
- Équipement : smartphone Android d’entrée de gamme, WhatsApp, Mobile Money.
- Besoins : acheteurs fiables, prix clair, moins de pertes, suivi simple.
- Frustrations : intermédiaires, pas de suivi écrit, peu de conseils.
- Attentes : français, simple, rapide, Mobile Money.

### 2.2 Acheteuse — Chantal Mballa, 34 ans (restaurant)

- Besoins : approvisionnement régulier (plantain, manioc, volaille) à prix connu.
- Frustrations : prix variables, qualité irrégulière, déplacements au marché.
- Attentes : photos + prix, commande téléphone, Mobile Money, notification « commande prête ».

> Validation terrain (Souop) : confirmer ou ajuster ces personas après 3 à 5 entretiens réels.

---

## 3. Concurrents vérifiés (Cameroun)

| Acteur | Positionnement | Enseignement pour le projet |
|--------|----------------|-----------------------------|
| **Jangolo** | Marché en ligne de produits agricoles | Livraison et confiance entre inconnus |
| **WaziEats** | Produits alimentaires et livraison | Fraîcheur et rapidité |
| **Exen1** | Plateforme de vente de produits agricoles | Parcours de commande et tarifs |

Les noms Agrix, Agro-Smart, Agri-Ops cités en amont **n’ont pas pu être confirmés** et ne doivent plus être utilisés.

### Concurrents indirects

- Marché physique d’Ambam ;
- Intermédiaires et grossistes ;
- Groupes WhatsApp / Facebook de vente ;
- Vente au bord de route.

---

## 4. Différenciation visée

| Critère | Positionnement AgriElevage Ambam |
|---------|----------------------------------|
| Ancrage | Local Ambam / Vallée-du-Ntem |
| Confiance | Vendeurs identifiés et validés par un admin |
| Paiement | Mobile Money (CamPay) + paiement à la livraison |
| Usage | Français, mobile first, connexion faible (PWA) |
| Périmètre MVP | Catalogue, commande, suivi — sans messagerie native ni flotte propre |

---

## 5. Hypothèses de marché (à vérifier sur le terrain)

| ID | Hypothèse | Comment vérifier | Statut |
|----|-----------|-----------------|--------|
| H-01 | Les producteurs utilisent déjà WhatsApp et Mobile Money | Entretiens vendeurs | ⏳ À valider |
| H-02 | Un restaurant local commande plusieurs fois par semaine | Entretien acheteur type Chantal | ⏳ À valider |
| H-03 | Le prix affiché en ligne doit coller au marché local ±10 % | Relevés marché Ambam | ⏳ À valider |
| H-04 | La livraison courte distance (ville / villages proches) est attendue | Entretiens + zones | ⏳ À valider |
| H-05 | La validation des vendeurs rassure plus qu’un groupe WhatsApp ouvert | Entretiens acheteurs | ⏳ À valider |

---

## 6. Plan d’entretiens terrain (Souop)

Minimum recommandé avant la fin du Sprint 1 :

| Public | Nombre cible | Thèmes |
|--------|:------------:|--------|
| Producteurs / éleveurs | 3–5 | Canaux de vente, prix, pertes, smartphone |
| Acheteurs (ménage / resto / commerçant) | 3–5 | Fréquence d’achat, confiance, paiement |
| Observation marché Ambam | 1 session | Prix, volumes, praticité |

Grille courte (à remplir hors dépôt si données personnelles) :

1. Comment vendez-vous / achetez-vous aujourd’hui ?
2. Qu’est-ce qui vous ferait utiliser une appli ?
3. Mobile Money : fréquence et freins ?
4. Livraison ou retrait : préférence ?
5. Prix typiques des 3 produits les plus vendus / achetés ?

---

## 7. Synthèse pour le backlog

- Prioriser **catalogue simple + confiance (validation vendeur)** avant les options avancées.
- Garder **paiement à la livraison** comme filet de sécurité (R-01).
- Former les utilisateurs pendant le pilote (P-02) : le numérique n’est pas acquis.

---

## 8. Prochaine action

| Action | Responsable | Livrable |
|--------|-------------|----------|
| Réaliser les entretiens et relever les prix | Souop | Compléter §5 (statuts) + note de synthèse |
| Intégrer les retours dans le backlog | Gildas + Souop | Mise à jour `08-backlog.md` si besoin |
