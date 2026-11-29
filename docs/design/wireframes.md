# Wireframes : AgriElevage Ambam

Tâche **S0-10** · Responsable : Angue Loana · Appui : Abba

> Version 0.1, basse fidélité, **mobile first (360 px)**. Les couleurs et polices sont dans [`charte-graphique.md`](charte-graphique.md).
> Les maquettes sont à valider avec le client (Souop) avant le développement des pages du Sprint 1.
> Écrans de ce document : Sprint 1 (comptes et catalogue). Les écrans des Sprints 2 et 3 (tableau de bord, administration, panier, commandes, avis) sont dans [`wireframes-sprints-2-3.md`](wireframes-sprints-2-3.md).

## Légende

| Symbole | Sens |
|---------|------|
| `[ Texte ]` | Bouton (hauteur 44 px minimum) |
| `[______]` | Champ de saisie, avec libellé au-dessus |
| `[v]` | Liste déroulante |
| `(img)` | Photo (ratio 4:3, chargement différé) |
| `<` | Retour |
| `*` | Champ obligatoire |

Le texte entre guillemets est le texte affiché, en français.

---

## 1. Navigation (S1-08)

### Mobile (moins de 768 px)

En haut : logo et accès rapide. En bas : barre fixe de 4 entrées maximum.

```
+----------------------------------+
| AgriElevage Ambam      [Panier 2]|  <- en-tête (56 px)
+----------------------------------+
|                                  |
|        contenu de la page        |
|                                  |
+----------------------------------+
| Accueil | Produits | Cmd | Profil|  <- barre du bas (56 px)
+----------------------------------+
```

| Utilisateur | Barre du bas |
|-------------|--------------|
| Visiteur | Accueil · Produits · Connexion |
| Acheteur | Accueil · Produits · Commandes · Profil |
| Vendeur | Accueil · Mes produits · Commandes · Profil |

- Le panier (acheteur) sera dans l'en-tête avec le nombre d'articles (S3-09) ; l'entrée « Commandes » sera ajoutée à la barre avec S3-10.
- Le tableau de bord vendeur est accessible depuis « Profil » en Sprint 1, puis depuis la barre en Sprint 2.
- Implémenté en Sprint 1 (S1-08) : visiteur = Accueil · Produits · Connexion ; acheteur = Accueil · Produits · Profil ; vendeur = Accueil · Mes produits · Profil.
- À partir de 768 px : menu horizontal en haut, plus de barre du bas.

---

## 2. Accueil `/` (S1-08)

```
+----------------------------------+
| AgriElevage Ambam      [Panier 0]|
+----------------------------------+
|  Achetez directement aux         |
|  producteurs d'Ambam             |
|  [ Voir les produits ]           |
+----------------------------------+
| Que cherchez-vous ?              |
| [Rechercher un produit... ]      |
+----------------------------------+
| Catégories                       |
| +--------+ +--------+ +--------+ |
| |Cultures| |Élevage | | Autres | |
| +--------+ +--------+ +--------+ |
+----------------------------------+
| Produits récents                 |
| +-----------+ +-----------+      |
| |   (img)   | |   (img)   |      |
| | Plantain  | | Poulet    |      |
| | 2 500 FCFA| | 3 000 FCFA|      |
| +-----------+ +-----------+      |
|        [ Voir tout ]             |
+----------------------------------+
| Vous produisez ?                 |
| [ Devenir vendeur ]              |
+----------------------------------+
| Accueil | Produits | Cmd | Profil|
+----------------------------------+
```

États : chargement (cartes grises), erreur (« Impossible de charger. [ Réessayer ] »), aucun produit (« Aucun produit pour le moment »).

---

## 3. Catalogue `/catalogue` (S1-11)

```
+----------------------------------+
| < Produits                [Panier]|
+----------------------------------+
| [Rechercher...             ] [OK]|
| [ Filtres (2) ]    Trier : [v]   |
+----------------------------------+
| +------------------------------+ |
| | (img)  Plantain (régime)     | |
| |        2 500 FCFA / pièce    | |
| |        Ambam · Pascal O.     | |
| |        [ Ajouter au panier ] | |
| +------------------------------+ |
| +------------------------------+ |
| | (img)  Poulet de chair       | |
| |        3 000 FCFA / pièce    | |
| |        Ambam · GIC Espoir    | |
| |        Épuisé                | |
| +------------------------------+ |
|        [ Charger plus ]          |
+----------------------------------+
```

**Panneau Filtres** (s'ouvre en plein écran) :

```
+----------------------------------+
| Filtres                      [X] |
| Catégorie        [v]             |
| Localité         [v]             |
| Prix minimum     [______] FCFA   |
| Prix maximum     [______] FCFA   |
| Vendeur          [v]             |
| [ Réinitialiser ]  [ Appliquer ] |
+----------------------------------+
```

- Tri : prix croissant, prix décroissant, plus récent.
- Produit épuisé : badge « Épuisé », pas de bouton d'achat (EF-14).
- Liste vide : « Aucun produit ne correspond. [ Effacer les filtres ] ».
- Pagination par « Charger plus » (20 produits par page, plus léger qu'un défilement infini).

---

## 4. Fiche produit `/produits/:id` (S1-11)

```
+----------------------------------+
| < Plantain (régime)       [Panier]|
+----------------------------------+
| +------------------------------+ |
| |            (img)             | |
| +------------------------------+ |
|  o o o o o   (jusqu'à 5 photos)  |
| Plantain (régime)                |
| 2 500 FCFA / pièce               |
| [En stock : 40]                  |
| Disponible jusqu'au 15/12/2026   |
| Ambam                            |
+----------------------------------+
| Description                      |
| Plantain frais, récolté cette    |
| semaine...                       |
+----------------------------------+
| Vendeur                          |
| Pascal Ondoua  [Validé]          |
| Ambam · Individuel               |
| [ Voir le profil du vendeur ]    |
+----------------------------------+
| Quantité  [ - ]  1  [ + ]        |
| [ Ajouter au panier ]            |   <- fixé en bas de l'écran
+----------------------------------+
```

- « Signaler ce produit » en lien discret en bas (utilisateur connecté, Sprint 2).
- Si produit désactivé ou épuisé : bouton remplacé par « Produit indisponible ».
- Le bouton d'ajout au panier sera branché au Sprint 3.

---

## 5. Profil public du vendeur `/vendeurs/:id` (S1-09)

```
+----------------------------------+
| < Vendeur                        |
+----------------------------------+
|  (logo)  Pascal Ondoua           |
|          [Validé]                |
|  Individuel · Ambam              |
+----------------------------------+
| À propos                         |
| Planteur-éleveur : cacao,        |
| plantain, manioc, volaille.      |
+----------------------------------+
| Note : 4,5 / 5 (12 avis)         |   <- Sprint 3
+----------------------------------+
| Ses produits                     |
| +-----------+ +-----------+      |
| |   (img)   | |   (img)   |      |
| +-----------+ +-----------+      |
|        [ Voir tous ]             |
+----------------------------------+
```

---

## 6. Connexion `/connexion` et inscription `/inscription` (S1-10, appui)

```
+----------------------------------+
| AgriElevage Ambam                |
| Connexion                        |
|                                  |
| Téléphone *                      |
| [ 6XX XX XX XX              ]    |
| Mot de passe *                   |
| [ ********              ] [Voir] |
|                                  |
| [ Se connecter ]                 |
| Mot de passe oublié ?            |
| ---------- ou ----------         |
| Pas de compte ? [ Créer un compte]|
+----------------------------------+
```

```
+----------------------------------+
| < Créer un compte                |
| Je suis *                        |
| ( ) Acheteur   ( ) Vendeur       |
| Nom complet *                    |
| [__________________________]     |
| Téléphone *                      |
| [ 6XX XX XX XX              ]    |
| Email (facultatif)               |
| [__________________________]     |
| Localité *                       |
| [v]                              |
| Mot de passe *                   |
| [ ********              ] [Voir] |
| Au moins 8 caractères            |
| [ Créer mon compte ]             |
+----------------------------------+
```

- Les erreurs sont affichées sous le champ, en rouge avec le préfixe « Erreur : » (jamais la couleur seule).
- Exemple : « Erreur : ce numéro est déjà utilisé. »
- Le bouton « Voir » affiche le mot de passe (utile sur petit clavier).

---

## 7. Profil utilisateur `/profil` (S1-09)

### Acheteur

```
+----------------------------------+
| Mon profil                       |
+----------------------------------+
|  (avatar)  Chantal Mballa        |
|            Acheteuse             |
+----------------------------------+
| Nom complet                      |
| [ Chantal Mballa           ]     |
| Téléphone                        |
| [ 6XX XX XX XX             ]     |
| E-mail (facultatif)              |
| [ ______________________   ]     |
| [ Enregistrer ]                  |
+----------------------------------+
| [ Se déconnecter ]               |
+----------------------------------+
```

### Vendeur (en plus)

```
+----------------------------------+
| Mon exploitation                 |
| Statut : [En attente de validation]
|   (ou Validé / Rejeté / Suspendu)|
| Nom d'exploitation *             |
| [__________________________]     |
| Type *  ( ) Individuel           |
|         ( ) GIC  ( ) Coopérative |
| Description                      |
| [__________________________]     |
| [ Enregistrer ]                  |
+----------------------------------+
```

- Message pour un vendeur non validé : « Votre compte doit être validé avant de publier un produit. »
- Un vendeur « Rejeté » ou « Suspendu » voit le motif donné par l'administrateur.

---

## 8. Mes produits `/vendeur/produits` (S1-12, appui)

```
+----------------------------------+
| Mes produits                     |
| [ + Publier un produit ]         |
+----------------------------------+
| +------------------------------+ |
| | (img) Plantain (régime)      | |
| |       2 500 FCFA · Stock 40  | |
| |       [Actif]                | |
| |       [ Modifier ] [ Retirer]| |
| +------------------------------+ |
| +------------------------------+ |
| | (img) Manioc (sac)           | |
| |       Stock 3  [Stock bas]   | |
| +------------------------------+ |
+----------------------------------+
```

Liste vide : « Vous n'avez pas encore de produit. [ Publier mon premier produit ] ».

---

## 9. Publier un produit `/vendeur/produits/nouveau` (S1-12, appui)

```
+----------------------------------+
| < Publier un produit             |
| Photos (5 maximum)               |
| [+ Ajouter] (img) (img)          |
| Nom du produit *                 |
| [__________________________]     |
| Catégorie *          [v]         |
| Description                      |
| [__________________________]     |
| Prix (FCFA) *                    |
| [______]                         |
| Unité *     ( ) kg ( ) pièce     |
|             ( ) lot              |
| Quantité disponible *            |
| [______]                         |
| Localité *           [v]         |
| Disponible jusqu'au              |
| [ jj/mm/aaaa ]                   |
| [ Publier ]                      |
+----------------------------------+
```

- Photos : type JPEG/PNG/WebP, taille maximale affichée sous le bouton ; aperçu avant envoi.
- Prix : nombre entier, sans décimales.
- Pendant l'envoi : bouton en état « chargement », impossible de cliquer deux fois.
- Bouton « Publier » désactivé avec message si le vendeur n'est pas encore validé.

---

## Récapitulatif des écrans et routes

| # | Écran | Route | Tâche | Accès |
|---|-------|-------|-------|-------|
| 1 | Navigation | (tous) | S1-08 | Tous |
| 2 | Accueil | `/` | S1-08 | Public |
| 3 | Catalogue + filtres | `/catalogue` | S1-11 | Public |
| 4 | Fiche produit | `/produits/:id` | S1-11 | Public |
| 5 | Profil public vendeur | `/vendeurs/:id` | S1-09 | Public |
| 6 | Connexion, inscription | `/connexion`, `/inscription` | S1-10 | Public |
| 7 | Profil utilisateur | `/profil` | S1-09 | Connecté |
| 8 | Mes produits | `/vendeur/produits` | S1-12 | Vendeur |
| 9 | Publier un produit | `/vendeur/produits/nouveau` | S1-12 | Vendeur |

## Points à valider avec le client

- [ ] Connexion par **téléphone** et mot de passe (conforme à EF-01).
- [ ] Barre de navigation du bas : entrées retenues pour chaque rôle.
- [ ] Liste des localités proposées (Ambam et alentours ?).
- [ ] **Localité de l'utilisateur** : EF-04 la prévoit, mais l'entité `User` de `docs/03-architecture.md` n'a pas ce champ (seul `SellerProfile` a une localité). Le profil utilisateur n'affiche donc pas de localité pour l'instant : à trancher avec l'équipe back-end.
- [ ] Catégories affichées sur l'accueil (cultures, élevage, autres ?).
- [ ] Pagination par « Charger plus » plutôt que par numéros de page.

## À faire ensuite

- [x] Écrans Sprints 2 et 3 : voir [`wireframes-sprints-2-3.md`](wireframes-sprints-2-3.md).
- [x] Version haute fidélité des écrans 2, 3 et 4 : l'accueil, le catalogue et la fiche produit sont réalisés dans l'application avec la charte (`npm run dev`) ; des captures d'écran seront ajoutées pour la validation client.
