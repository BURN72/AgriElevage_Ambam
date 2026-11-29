# Assets de marque

Sources des logos et images de marque. Les fichiers **servis** par l'application sont copiés dans `frontend/public/` (voir la charte : [`../design/charte-graphique.md`](../design/charte-graphique.md)).

## `logo/`

| Fichier | Rôle |
|---------|------|
| `logo-horizontal.svg` / `.png` | Logo complet (symbole + nom) sur fond crème |
| `logo-horizontal-sombre.svg` / `.png` | Même logo sur fond vert foncé |
| `logo-symbole.svg` | Symbole seul, fond vert (favicon, petits formats) |
| `logo-symbole-clair.svg` | Symbole sur fond crème |
| `logo-symbole-monochrome.svg` | Symbole en une couleur (impression) |
| `logo-symbole-192.png` | Icône 192 px (écran d'accueil, PWA) |
| `logo-symbole-512.png` | Icône 512 px (PWA) |
| `logo-symbole-1024.png` | Haute définition (stores, présentation) |

### Correspondance avec l'application

| Source (`docs/assets/logo/`) | Copie (`frontend/public/`) |
|------------------------------|----------------------------|
| `logo-horizontal.svg` | `logo-horizontal.svg` |
| `logo-horizontal-sombre.svg` | `logo-horizontal-sombre.svg` |
| `logo-symbole.svg` | `logo-symbole.svg` |
| `logo-symbole-192.png` | `icons/icon-192.png` |
| `logo-symbole-512.png` | `icons/icon-512.png` |

Après un remplacement dans `docs/assets/logo/`, recopier les fichiers concernés dans `frontend/public/` (mêmes noms).
