# Wireframes : Sprints 2 et 3

Tâche **S0-10** (suite) · Responsable : Angue Loana · Appui : Abba

> Version 0.1, basse fidélité, 360 px. Complète [`wireframes.md`](wireframes.md) (Sprint 1). Légende et règles : voir ce document et [`charte-graphique.md`](charte-graphique.md).
> À valider avec le client (Souop) avant le développement.

---

## Sprint 2

### 1. Tableau de bord vendeur `/vendeur/tableau-de-bord` (S2-07, S2-08)

Les chiffres sont simulés au Sprint 2 et réels à partir de S3-12.

```
+----------------------------------+
| Tableau de bord                  |
| Période : [ 7 jours v ]          |
+----------------------------------+
| +------------+ +------------+    |
| | Produits   | | Commandes  |    |
| | actifs     | |            |    |
| |     12     | |     8      |    |
| +------------+ +------------+    |
| +------------------------------+ |
| | Revenus de la période        | |
| |        45 000 FCFA           | |
| +------------------------------+ |
+----------------------------------+
| Stock bas                   (2)  |
| ! Manioc (sac)        reste 3    |
| ! Plantain            reste 5    |
|   [ Voir mes produits ]          |
+----------------------------------+
| Ventes par produit               |
| Plantain  ######## 18 000        |
| Poulet    #####    12 500        |
| Manioc    ###       7 500        |
| (graphique en barres horizontales)|
+----------------------------------+
| Ventes par jour                  |
|    .    ..                       |
|  ..  ...  ..   (courbe)          |
| lun mar mer jeu ven sam dim      |
+----------------------------------+
| Niveau de stock                  |
| Plantain  [########--] 40        |
| Manioc    [#---------]  3        |
+----------------------------------+
| [ Exporter en CSV ]              |
+----------------------------------+
```

- Chaque graphique a un **titre** et un **tableau de valeurs** lisible par un lecteur d'écran (alternative texte).
- Les barres du stock sont en `danger` sous le seuil, avec le texte « Stock bas » (pas la couleur seule).
- Période : 7 jours, 30 jours, 3 mois.
- États : chargement, erreur avec « Réessayer », aucune vente (« Aucune vente sur cette période »).
- Graphiques légers : pas d'animation longue, hauteur fixe de 220 px.

### 2. Vendeurs à valider `/admin/vendeurs` (S2-09, appui)

```
+----------------------------------+
| Vendeurs                         |
| Statut : [ En attente v ]        |
+----------------------------------+
| +------------------------------+ |
| | Ferme Ondoua                 | |
| | Individuel · Ambam           | |
| | [En attente de validation]   | |
| | [ Valider ] [ Rejeter ]      | |
| +------------------------------+ |
| +------------------------------+ |
| | GIC Espoir        [Validé]   | |
| | [ Suspendre ]                | |
| +------------------------------+ |
+----------------------------------+
```

- « Rejeter » et « Suspendre » ouvrent une fenêtre avec un champ **motif** obligatoire.
- Chaque action est confirmée par un message et enregistrée dans le journal d'audit.

### 3. Signalements `/admin/signalements` et journal `/admin/journal` (S2-09, appui)

```
+----------------------------------+
| Signalements                     |
| [ Ouverts v ]                    |
| +------------------------------+ |
| | Produit : Poulet de chair    | |
| | Motif : prix trompeur        | |
| | Par : Chantal M. · 12/12     | |
| | [ Masquer le produit ]       | |
| | [ Clore le signalement ]     | |
| +------------------------------+ |
+----------------------------------+
```

```
+----------------------------------+
| Journal d'audit                  |
| 12/12 14:02  Admin  Validation   |
|              vendeur Ferme O.    |
| 12/12 13:40  Admin  Produit      |
|              masqué : Poulet     |
+----------------------------------+
```

### 4. Signaler un produit (S2-09, appui)

```
+----------------------------------+
| Signaler ce produit          [X] |
| Motif *                          |
| ( ) Prix trompeur                |
| ( ) Produit interdit             |
| ( ) Photo inappropriée           |
| ( ) Autre                        |
| Précisions                       |
| [__________________________]     |
| [ Envoyer le signalement ]       |
+----------------------------------+
```

### 5. Installation de l'application, PWA (S2-10, appui)

```
+----------------------------------+
| Installer AgriElevage sur votre  |
| téléphone pour y accéder plus    |
| vite.                            |
| [ Installer ]    [ Plus tard ]   |
+----------------------------------+
```

```
+----------------------------------+
| ! Vous êtes hors connexion.      |
| Les pages déjà vues restent      |
| disponibles.                     |
+----------------------------------+
```

- Le bandeau hors connexion apparaît en haut de l'écran, avec une icône et du texte.
- Les actions qui demandent le réseau (payer, publier) affichent « Connexion requise » et sont désactivées.

---

## Sprint 3

### 6. Panier `/panier` (S3-09, appui)

```
+----------------------------------+
| Mon panier                       |
+----------------------------------+
| Ferme Ondoua                     |
| +------------------------------+ |
| | (img) Plantain               | |
| |  2 500 FCFA / pièce          | |
| |  [ - ]  2  [ + ]  [Retirer]  | |
| +------------------------------+ |
| Sous-total          5 000 FCFA   |
+----------------------------------+
| GIC Espoir                       |
| +------------------------------+ |
| | (img) Poulet                 | |
| |  3 000 FCFA / pièce          | |
| |  [ - ]  1  [ + ]  [Retirer]  | |
| +------------------------------+ |
| Sous-total          3 000 FCFA   |
+----------------------------------+
| Total              8 000 FCFA    |
| Vous recevrez 2 commandes (une   |
| par vendeur).                    |
| [ Passer la commande ]           |
+----------------------------------+
```

- Les produits sont **groupés par vendeur** : une commande par vendeur (règle métier 1).
- Panier vide : « Votre panier est vide. [ Voir les produits ] ».
- Stock insuffisant : message sous la ligne, bouton « + » désactivé.

### 7. Validation et paiement `/commande` (S3-09, appui)

```
+----------------------------------+
| < Valider la commande            |
| Retrait ou livraison *           |
| ( ) Retrait sur place            |
| ( ) Livraison                    |
|     Zone [v]  Frais 500 FCFA     |
|     Adresse [______________]     |
| Paiement *                       |
| ( ) Mobile Money                 |
|     Opérateur ( ) MTN ( ) Orange |
|     Numéro [ 6XX XX XX XX ]      |
| ( ) Paiement à la livraison      |
+----------------------------------+
| Total à payer       8 500 FCFA   |
| [ Payer 8 500 FCFA ]             |
+----------------------------------+
```

```
+----------------------------------+
| Paiement en cours...             |
| Confirmez sur votre téléphone    |
| avec votre code secret.          |
| (animation légère)               |
| [ J'ai confirmé ]  [ Annuler ]   |
+----------------------------------+
```

- Le code secret Mobile Money n'est **jamais** saisi dans l'application.
- Échec ou expiration : « Le paiement n'a pas abouti. [ Réessayer ] [ Autre moyen ] ».

### 8. Mes commandes `/commandes` et suivi `/commandes/:id` (S3-10)

```
+----------------------------------+
| Mes commandes                    |
| +------------------------------+ |
| | Commande n° 125     12/12    | |
| | Ferme Ondoua    5 000 FCFA   | |
| | [En préparation]             | |
| +------------------------------+ |
| +------------------------------+ |
| | Commande n° 118     05/12    | |
| | GIC Espoir      3 000 FCFA   | |
| | [Livrée]                     | |
| +------------------------------+ |
+----------------------------------+
```

```
+----------------------------------+
| < Commande n° 125                |
| [En préparation]                 |
+----------------------------------+
| Suivi                            |
| (x) Confirmée        12/12 10:05 |
| (x) En préparation   12/12 11:30 |
| ( ) Prête                        |
| ( ) Livrée                       |
+----------------------------------+
| Articles                         |
| Plantain x2         5 000 FCFA   |
| Total               5 000 FCFA   |
| Retrait sur place · Ambam        |
+----------------------------------+
| [ Annuler la commande ]          |  <- avant la préparation seulement
| [ Télécharger le reçu ]          |
+----------------------------------+
```

- Statuts (badges) : En attente de paiement, Confirmée, En préparation, Prête, Livrée, Annulée. Chaque badge porte un **texte**.
- Cloche de notifications dans l'en-tête avec le nombre de non lues.

### 9. Commandes reçues, côté vendeur `/vendeur/commandes` (S3-10)

```
+----------------------------------+
| Commandes reçues                 |
| [ À préparer v ]                 |
| +------------------------------+ |
| | Commande n° 125   5 000 FCFA | |
| | Chantal M. · 670 00 00 00    | |
| | [Confirmée]                  | |
| | [ Passer en préparation ]    | |
| +------------------------------+ |
+----------------------------------+
```

- Un seul bouton d'action par commande, selon son statut : Préparer, Marquer prête, Marquer livrée.
- Annulation par le vendeur : fenêtre avec **motif** obligatoire.

### 10. Avis après livraison (S3-11)

```
+----------------------------------+
| Notez votre commande n° 118      |
| Vendeur : GIC Espoir             |
| Votre note *                     |
|  ( )1 ( )2 ( )3 ( )4 ( )5        |
|   (étoiles de 44 px minimum)     |
| Commentaire                      |
| [__________________________]     |
| [ Envoyer mon avis ]             |
+----------------------------------+
```

```
Sur le profil du vendeur :
+----------------------------------+
| Note : 4,5 / 5  (12 avis)        |
| Chantal M.   5/5   05/12         |
| « Produits frais, livraison ok » |
+----------------------------------+
```

- Les étoiles sont aussi accessibles comme **boutons radio** (« 4 sur 5 ») pour un lecteur d'écran.
- Un avis par commande livrée.

---

## Récapitulatif

| # | Écran | Route | Tâche | Accès |
|---|-------|-------|-------|-------|
| 1 | Tableau de bord | `/vendeur/tableau-de-bord` | S2-07, S2-08 | Vendeur |
| 2 | Vendeurs à valider | `/admin/vendeurs` | S2-09 | Admin |
| 3 | Signalements, journal | `/admin/signalements`, `/admin/journal` | S2-09 | Admin |
| 4 | Signaler | (fenêtre sur fiche produit ou vendeur) | S2-09 | Connecté |
| 5 | Installation, hors connexion | (bandeaux) | S2-10 | Tous |
| 6 | Panier | `/panier` | S3-09 | Acheteur |
| 7 | Validation et paiement | `/commande` | S3-09 | Acheteur |
| 8 | Mes commandes et suivi | `/commandes`, `/commandes/:id` | S3-10 | Connecté |
| 9 | Commandes reçues | `/vendeur/commandes` | S3-10 | Vendeur |
| 10 | Avis | (page après livraison) | S3-11 | Acheteur |

## Points à valider avec le client

- [ ] Période par défaut du tableau de bord (7 jours ?) et seuil de stock bas.
- [ ] Motifs de signalement proposés.
- [ ] Zones de livraison et frais affichés (S3-09).
- [ ] Texte du message d'installation de l'application.
