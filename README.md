# WOZT KDE Themes

Thèmes KDE Plasma générés depuis les **7 palettes JSON** du
[WOZT GTK Standard](https://github.com/wozt/wozt-gtk-standard)
(`examples/themes/*.json`). UI uniquement — pas de langues ni de CI/CD.

Chaque palette produit **4 composants KDE** :

| Composant | Emplacement | Rôle |
|---|---|---|
| Color scheme | `~/.local/share/color-schemes/Wozt<Name>.colors` | Couleurs des applis Qt/KDE (System Settings → Couleurs) |
| Desktop theme | `~/.local/share/plasma/desktoptheme/wozt-<id>/` | Panels, dialogues, chrome Plasma |
| Kvantum style | `~/.config/Kvantum/Wozt<Name>/` | Style des widgets Qt (boutons, menus, onglets…) |
| Global theme | `~/.local/share/plasma/look-and-feel/com.wozt.<id>/` | Package tout-en-un, un clic dans *Apparence → Thème global* |

Et **2 couches non-Qt** pour les applis GTK/Electron :

| Composant | Emplacement | Rôle |
|---|---|---|
| GTK colors | `gtk/<Scheme>.colors.css` → `~/.config/gtk-{3,4}.0/colors.css` | Firefox, apps GTK, Electron (via GTK) |
| Titlebar assets | `gtk/assets/<Scheme>/` → `~/.config/gtk-3.0/assets/` | Boutons min/max/close custom (GTK3) |
| Devin theme | `devin/<id>.json` → `workbench.colorCustomizations` | Devin Desktop (fork VS Code) |
| Firefox theme | `firefox/<id>.userChrome.css` → profil Firefox `chrome/` | UI complète de Firefox (toolbar, onglets, urlbar) |

## Côté GTK / Firefox

```bash
./apply-gtk.sh ocean
```

Remplace `colors.css` dans `gtk-3.0` et `gtk-4.0` (sauvegarde `.bak-wozt`
créée automatiquement) et les SVG de barre de titre GTK3. Le module
`colorreload-gtk-module` recharge les apps GTK3 à chaud ; les apps GTK4 et
electroniques doivent être relancées.

## Côté Devin Desktop

```bash
python3 apply-devin.py ocean          # applique
python3 apply-devin.py ocean --remove # retire les surcharges WOZT
```

Fusionne ~170 clés `workbench.colorCustomizations` (éditeur, sidebar, panels,
terminal ANSI, git decorations, inputs, menus…) dans
`~/.config/Devin/User/settings.json` (sauvegarde `.bak-wozt`). Le thème de
couleur sélectionné dans Devin est conservé — les surcharges s'appliquent
par-dessus. Recharge la fenêtre (`Developer: Reload Window`) pour voir le
résultat.

## Côté Firefox

```bash
./apply-firefox.sh ocean                 # profil firefox-esr par défaut
./apply-firefox.sh ocean 06iexjb2.default-release  # autre profil
```

Écrit `chrome/userChrome.css` dans le profil (sauvegarde `.bak-wozt`) et
active `toolkit.legacyUserProfileCustomizations.stylesheets` via `user.js`.
**Redémarrer Firefox** pour appliquer — `about:profiles` permet de cibler un
profil précis.

## Discord

Discord est une app Electron avec son propre moteur de thème (CSS interne +
settings clair/sombre). Il ne peut pas être recoloré depuis l'extérieur de
façon propre — sa meilleure option reste BetterDiscord avec un thème CSS
dédié, qui n'existe pas encore pour ces palettes.

## Thèmes

`graphite`, `light`, `ocean`, `emerald`, `rose`, `lime` (Apple Lime), `steam-legacy`

## Installation

```bash
./install.sh
```

Installe tout en local (pas de sudo). **Prérequis pour le style Kvantum** :

```bash
sudo apt install qt6-style-kvantum
```

Sans ce paquet, les applis Qt utilisent le style par défaut ; les color
schemes et le thème global restent fonctionnels.

## Activation

```bash
./apply.sh ocean        # applique palette + desktop theme + kvantum + LNF
```

ou manuellement : *System Settings → Appearance → Global Theme* → `WOZT Ocean`.

## Régénération

Les palettes sources restent dans `wozt-gtk-standard`. Après modification :

```bash
python3 tools/generate.py [chemin-vers/examples/themes]   # thèmes KDE
python3 tools/generate_gtk.py [chemin-vers/examples/themes] # GTK + Devin
./install.sh        # installe les composants KDE
./apply-gtk.sh <id> # applique la couche GTK
python3 apply-devin.py <id> # applique la couche Devin
```

`tools/generate.py` dérive toutes les couleurs KDE (groupes KColorScheme,
ombres Kvantum, couleurs de sélection/texte de contraste) à partir des 11
couleurs de base de chaque palette. `tools/generate_gtk.py` produit les 84
variables `*_breeze` de `colors.css` (même logique de dérivation que la
config Ocean existante — vérifiée à ±4/255 près), les SVG de barre de titre
GTK3 recolorés, et le JSON `workbench.colorCustomizations` de Devin.

## Limites connues

- Les thèmes Kvantum n'ont pas de `.svg` dédié : Kvantum utilise son
  `default.svg` intégré, recoloré via le `.kvconfig`. Le rendu est volontairement
  sobre (style "flat").
- La décoration de fenêtre reste Breeze (pas d'Aurorae custom).
- `widgetStyle=Breeze` est utilisé par défaut pour appliquer la palette KDE
  aux widgets natifs. Kvantum reste disponible en option manuelle.

## Cross-toolkit coverage v2

Firefox internal pages are imported via userContent.css; ordinary sites are untouched. GTK 3/4 load palette aliases via gtk.css. Set `WOZT_GTK_WIDGETS=1` when applying GTK to enable optional direct widget overrides. Breeze is the default Qt style; Kvantum remains optional. Qt Quick/Kirigami depend on KDE platform integration. Restart applications. Flatpak, custom Qt styles, Electron and GTK4/libadwaita may require application-specific integration.
