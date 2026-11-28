# Diagrammes de cas d'utilisation

Les cas d'utilisation sont répartis en trois diagrammes pour rester lisibles. Ils correspondent aux exigences fonctionnelles de [../04-requirements.md](../04-requirements.md).

## Acteurs

| Acteur | Description |
|--------|-------------|
| **Visiteur** | Personne non connectée : consulte le catalogue, crée un compte |
| **Acheteur** | Visiteur connecté (hérite du visiteur) : commande, paie, suit ses commandes |
| **Vendeur** | Producteur, éleveur ou GIC validé : publie, gère stock et commandes |
| **Administrateur** | Valide les vendeurs, modère, traite les litiges |
| **CamPay** (externe) | Prestataire de paiement Mobile Money (MTN, Orange) |
| **Service SMS Orange** (externe) | Envoi des SMS aux événements clés |
| **Cloudinary** (externe) | Stockage et transformation des images |

Notation : les acteurs humains sont représentés par un bonhomme (à gauche) ; les **systèmes externes** sont représentés par un rectangle aux coins arrondis portant le stéréotype « system » (à droite).

## 1. Visiteur et acheteur

![Cas d'utilisation : visiteur et acheteur](uc-visiteur-acheteur.png)

Exigences liées : EF-01 à EF-04, EF-11 à EF-13, EF-21, EF-25 à EF-34, EF-39 à EF-41.

## 2. Vendeur

![Cas d'utilisation : vendeur](uc-vendeur.png)

Exigences liées : EF-05, EF-08 à EF-10, EF-14 à EF-18, EF-27 à EF-29, EF-34, EF-41.

## 3. Administrateur

![Cas d'utilisation : administrateur](uc-administrateur.png)

Exigences liées : EF-19 à EF-23, EF-37.

## Fichiers

Versions vectorielles : `uc-visiteur-acheteur.svg`, `uc-vendeur.svg`, `uc-administrateur.svg`. Sources Graphviz : `sources/*.dot`, générées par `sources/gen_usecases.py`.
