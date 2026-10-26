# DESIGN.md

Charte de l'interface de consultation (`interface/static/style.css`). Plan : `docs/plans/2026-10-27-interface.md`.

## Scène

Amad, à son bureau en journée, relit brouillon par brouillon avant de les valider, comme on relit du courrier
avant de le signer. Lumière de bureau, lecture attentive : thème clair.

## Couleur (OKLCH, stratégie « Restrained »)

| Rôle | Valeur | Usage |
| --- | --- | --- |
| `--fond` | `oklch(1 0 0)` | page |
| `--panneau` | `oklch(0.975 0.004 255)` | barre latérale, en-têtes de tableau, panneaux secondaires |
| `--trait` | `oklch(0.915 0.007 255)` | bordures, séparateurs |
| `--encre` | `oklch(0.235 0.02 258)` | texte courant (contraste supérieur à 13:1) |
| `--encre-douce` | `oklch(0.47 0.018 258)` | texte secondaire (supérieur à 5,5:1 sur blanc) |
| `--cobalt` | `oklch(0.5 0.17 258)` | liens, sélection, focus, barres de l'entonnoir |
| `--cobalt-pale` | `oklch(0.955 0.025 258)` | ligne sélectionnée, surlignage léger |

États (pastilles de statut, pâles avec texte foncé de la même teinte) : en cours (cobalt), brouillon à relire
(ambre `oklch(0.93 0.06 85)` / `oklch(0.42 0.09 70)`), validé ou envoyé (vert `oklch(0.94 0.05 155)` /
`oklch(0.4 0.09 155)`), écarté (gris neutre), désinscrit ou erreur (rouge `oklch(0.94 0.04 25)` /
`oklch(0.45 0.14 27)`). Citation surlignée : `mark` jaune pâle `oklch(0.95 0.08 100)`.

## Typographie

- IBM Plex Sans 400/500/600 : toute l'interface. Corps 14px, échelle 1,125 (12 · 13 · 14 · 16 · 18 · 20 · 24).
- IBM Plex Serif 400/italique : texte des emails et citations, 17px, interligne 1,6, 64 caractères au plus.
- IBM Plex Mono 400 : SIREN, tokens, identifiants, extraits du site. Chiffres tabulaires partout dans les tableaux.

## Composants

- Barre latérale fixe (220px) : nom de l'outil, navigation, campagne en bas. En haut sur petit écran.
- Tableaux : en-tête collant, lignes de 40px, survol en `--panneau`, ligne entière cliquable, chiffres alignés à
  droite.
- Pastilles de statut : 22px de haut, coins de 6px, pas de bordure.
- Entonnoir : une ligne par étape, barre horizontale proportionnelle, nombres en clair à côté.
- Lettre : objet en Plex Sans 18px, corps en Serif, pied de mail séparé par un filet et en texte secondaire.
- Focus : anneau cobalt de 2px avec 2px d'écart, visible au clavier seulement.

## Mouvement

150 à 200 ms, `cubic-bezier(0.22, 1, 0.36, 1)` ; seulement pour les survols, le focus et le changement de
brouillon dans la boîte de lecture. Rien avec `prefers-reduced-motion: reduce`.
