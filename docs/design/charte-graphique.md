# Charte graphique : AgriElevage Ambam

Tâche **S0-09** · Responsable : Angue Loana · Appui : Abba

> Version 0.1, proposition à valider avec le client (Souop) et l'équipe.
> Les valeurs techniques sont dans `frontend/src/styles/theme.css`. En cas de changement, modifier les deux fichiers ensemble.

## 1. Principes

- **Simple** : une action principale par écran, des mots courts en français.
- **Léger** : polices du système (aucun téléchargement), pas d'image décorative lourde.
- **Lisible en plein soleil** : contrastes élevés, texte jamais en dessous de 16 px.
- **Tactile** : zones cliquables de 44 px minimum, écran de départ 360 px.

## 2. Couleurs

| Rôle | Nom du token | Valeur | Usage | Contraste |
|------|--------------|--------|-------|-----------|
| Principale | `primary` | `#2E7D32` | Boutons principaux, liens, en-tête | 5,13:1 sur blanc |
| Principale foncée | `primary-dark` | `#1B5E20` | Survol, texte sur fond vert clair | 7,87:1 sur blanc |
| Principale claire | `primary-50` / `primary-100` | `#E8F5E9` / `#C8E6C9` | Fonds de zones, badges | texte `primary-dark` : 7,0:1 |
| Accent | `accent` | `#B45309` | Appels à l'action secondaires, promotions | 5,02:1 sur blanc |
| Fond de page | `canvas` | `#FAF7F0` | Arrière-plan de l'application | |
| Surface | `surface` | `#FFFFFF` | Cartes, formulaires | |
| Texte | `ink` | `#1F2937` | Texte courant | 13,72:1 sur fond de page |
| Texte discret | `ink-muted` | `#4B5563` | Aides, dates, légendes | 7,06:1 sur fond de page |
| Bordure de champ | `line-strong` | `#6B7280` | Contour des champs de formulaire | ≥ 3:1 |
| Séparateur | `line` | `#D1D5DB` | Filets décoratifs uniquement | |
| Erreur | `danger` | `#B91C1C` | Messages d'erreur, suppression | 6,47:1 sur blanc |
| Information | `info` | `#1D4ED8` | Information, anneau de focus | 6,70:1 sur blanc |
| Alerte | `warning` | `#92400E` sur `#FFFBEB` | Avertissements | 6,84:1 |
| Succès | `success` | `#2E7D32` | Confirmations | 5,13:1 sur blanc |

**Règle** : une information ne repose jamais sur la couleur seule. Ajouter une icône ou un texte (ex. « Erreur : … »).

## 3. Typographie

- Police : pile système `system-ui, Roboto, Arial, sans-serif` (Roboto sur la plupart des Android).
- Corps de texte : 16 px, interligne 1,5.
- Titre de page : 24 px gras. Titre de section : 20 px gras. Petit texte : 14 px minimum.
- Prix : gras, en FCFA, entier, avec espace pour les milliers (ex. `2 500 FCFA`).

## 4. Forme et espacement

- Rayon : cartes `0,75 rem` (`rounded-card`), champs et boutons `0,5 rem` (`rounded-control`).
- Ombre légère des cartes (`shadow-card`).
- Espacement sur une grille de 4 px (échelle Tailwind).
- Marges latérales de page : 16 px sur mobile.

## 5. Composants de base (à construire en S1-07)

| Composant | Règles |
|-----------|--------|
| Bouton | Variantes `primary`, `secondary`, `danger`, `ghost`. Hauteur ≥ 44 px, état chargement, état désactivé. |
| Champ de formulaire | Libellé toujours visible au-dessus, contour `line-strong`, message d'erreur sous le champ en `danger`. |
| Carte produit | Image (ratio 4:3, chargement différé), nom, prix, vendeur, bouton « Ajouter ». |
| Badge de statut | Texte + couleur (voir cycle de commande dans `docs/03-architecture.md`). |
| Message d'état | Trois modèles obligatoires : chargement, erreur (avec « Réessayer »), liste vide. |
| Navigation | Barre du bas sur mobile (4 entrées max), menu complet à partir de 768 px. |

## 6. Accessibilité (ENF-15)

- Zones tactiles ≥ 44 px (`--spacing-touch`, appliqué globalement dans `index.css`).
- Anneau de focus visible de 3 px (`info`).
- Libellé sur chaque champ ; `aria-label` sur les boutons qui n'ont qu'une icône.
- Animations réduites si l'utilisateur le demande (`prefers-reduced-motion`).

## 7. À valider

- [ ] Palette validée par le client.
- [ ] Logo et nom affiché (à fournir).
- [ ] Maquettes (S0-10) alignées sur cette charte.
