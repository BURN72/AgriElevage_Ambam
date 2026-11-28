# Diagramme de classes

Modèle de données du back-end (applications Django `accounts`, `catalog`, `orders`, `payments`, `deliveries`, `reviews`, `notifications`, `moderation`). Il détaille la section 3 de [../03-architecture.md](../03-architecture.md).

![Diagramme de classes](diagramme-de-classes.png)

Version vectorielle : [diagramme-de-classes.svg](diagramme-de-classes.svg). Source : [sources/classes.dot](sources/classes.dot), générée par `sources/gen_classes.py` (Graphviz).

## Règles de gestion

- Une **commande concerne un seul vendeur** : un panier multi-vendeurs crée plusieurs commandes.
- Le prix unitaire est **copié dans `OrderItem`** pour conserver l'historique.
- Le stock est décrémenté dans une **transaction atomique** à la création de la commande (`Product.decrease_stock`) et restitué en cas d'annulation ou d'expiration (`restore_stock`).
- Un produit a au plus **5 images** ; une commande a au plus un paiement, une livraison et un avis.
- Les paiements sont **idempotents** : `external_reference` est unique et `handle_webhook` revérifie le statut auprès de CamPay avant toute mise à jour.
- Les montants sont des **entiers en FCFA** (pas de décimales).

## Énumérations

| Type | Valeurs |
|------|---------|
| `Role` | `buyer`, `seller`, `admin` |
| `SellerType` | `individual`, `gic`, `cooperative` |
| `SellerStatus` | `pending`, `approved`, `rejected`, `suspended` |
| `CategoryKind` | `agriculture`, `livestock` |
| `Unit` | `kg`, `piece`, `lot` |
| `OrderStatus` | `AWAITING_PAYMENT`, `CONFIRMED`, `IN_PREPARATION`, `READY`, `DELIVERED`, `CANCELLED` |
| `DeliveryMode` | `pickup`, `delivery` |
| `PaymentMethod` | `mobile_money`, `cash_on_delivery` |
| `Operator` | `mtn`, `orange` |
| `PaymentStatus` | `pending`, `success`, `failed`, `refunded` |
| `DeliveryStatus` | `pending`, `in_transit`, `delivered` |
| `Channel` | `in_app`, `sms` |
| `ReportStatus` | `open`, `resolved` |

## Remarques

- `MarketPrice` est **optionnelle** (prix de référence, priorité C) : elle n'a pas de lien direct avec les autres classes.
- `Order.cancel(reason)` n'est autorisée que depuis `AWAITING_PAYMENT` ou `CONFIRMED` (voir le cycle de vie dans [../03-architecture.md](../03-architecture.md)).
