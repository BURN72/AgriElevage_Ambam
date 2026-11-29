# Charte graphique : AgriElevage Ambam

Tâche **S0-09** · Responsable : Angue Loana · Appui : Abba

> Version 0.2 (couleurs alignées sur le logo), proposition à valider avec le client (Souop) et l'équipe.
> Les valeurs techniques sont dans `frontend/src/styles/theme.css`. En cas de changement, modifier les deux fichiers ensemble.

## 1. Principes

- **Simple** : une action principale par écran, des mots courts en français.
- **Léger** : polices du système (aucun téléchargement), pas d'image décorative lourde.
- **Lisible en plein soleil** : contrastes élevés, texte jamais en dessous de 16 px.
- **Tactile** : zones cliquables de 44 px minimum, écran de départ 360 px.

## 2. Couleurs

Les couleurs viennent du **logo** (`docs/assets/logo/`) : vert foncé, crème et point doré.

| Rôle | Nom du token | Valeur | Usage | Contraste |
|------|--------------|--------|-------|-----------|
| Principale | `primary` | `#1F5C3A` | Boutons principaux, liens, titres forts | 7,92:1 sur blanc |
| Principale très foncée | `primary-dark` | `#123D27` | Survol, texte sur fond vert clair | 11,49:1 sur fond de page |
| Principale claire | `primary-50` / `primary-100` | `#E7F0EA` / `#CFE3D6` | Fonds de zones, badges | texte `primary-dark` : 10,5:1 / 9,1:1 |
| Or du logo | `gold` | `#E0A64B` | Formes décoratives uniquement, **jamais pour du texte** | |
| Accent (texte) | `accent` | `#8A5A0F` | Appels à l'action secondaires, mise en avant | 5,92:1 sur blanc |
| Fond d'accent | `accent-50` / `accent-dark` | `#FBF3E2` / `#6B4409` | Bandeaux (ex. « Vous produisez ? ») | 7,74:1 |
| Fond de page | `canvas` | `#FBF8F1` | Arrière-plan et en-tête (même crème que le logo) | |
| Surface | `surface` | `#FFFFFF` | Cartes, formulaires | |
| Texte | `ink` | `#1F2937` | Texte courant | 13,84:1 sur fond de page |
| Texte discret | `ink-muted` | `#4B5563` | Aides, dates, légendes | 7,13:1 sur fond de page |
| Bordure de champ | `line-strong` | `#6B7280` | Contour des champs de formulaire | 4,83:1 sur blanc |
| Séparateur | `line` | `#D1D5DB` | Filets décoratifs uniquement | |
| Erreur | `danger` | `#B91C1C` | Messages d'erreur, suppression | 6,47:1 sur blanc |
| Information | `info` | `#1D4ED8` | Information, anneau de focus | 6,70:1 sur blanc |
| Alerte | `warning` | `#92400E` sur `#FFFBEB` | Avertissements | 6,84:1 |
| Succès | `success` | `#1F5C3A` | Confirmations | 7,92:1 sur blanc |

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

## 7. Logo

Fichiers sources (toutes les variantes) : `docs/assets/logo/`. Fichiers utilisés par l'application : `frontend/public/`.

| Fichier dans `frontend/public/` | Usage |
|---------------------------------|-------|
| `logo-horizontal.svg` | En-tête du site (fond clair), composant `Logo` (variante `horizontal`, 152 × 40 px) |
| `logo-horizontal-sombre.svg` | Pour un fond vert foncé (variante `horizontal-dark`), par exemple une page de démarrage |
| `logo-symbole.svg` | Icône d'onglet (favicon) et petits formats (variante `symbol`) |
| `icons/icon-192.png`, `icons/icon-512.png` | Icône d'application : icône d'écran d'accueil iOS (`apple-touch-icon`) et PWA (manifeste à ajouter avec S2-10) |

Non copiés dans l'application (gardés dans `docs/assets/logo/`) : `logo-symbole-1024.png` (stores, présentation), `logo-symbole-clair.svg`, `logo-symbole-monochrome.svg` (impression en une couleur), versions PNG des logos horizontaux (documents, réseaux sociaux).

Règles d'usage :
- Fond clair : logo horizontal normal. Fond vert foncé : version sombre. Ne pas étirer ni recolorer.
- Taille minimale : 32 px de haut pour le symbole, 40 px pour le logo horizontal.
- Zone de protection : laisser autour du logo au moins la largeur du point doré.
- Le texte alternatif est « AgriElevage Ambam » (le nom est dans l'image).
- Le fond du logo horizontal est le même crème que `canvas`, il se fond dans l'en-tête.

## 8. À valider

- [ ] Palette validée par le client.
- [x] Logo fourni et intégré (`docs/assets/logo/` puis `frontend/public/`).
- [ ] Maquettes (S0-10) alignées sur cette charte.
