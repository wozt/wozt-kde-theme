# WOZT cross-toolkit integration, generated from existing palette values.
import re

CHROME = """/* WOZT full chrome v2 */
:root, #main-window, #navigator-toolbox, panel, menupopup {
  --lwt-accent-color: var(--toolbar-bgcolor) !important;
  --lwt-text-color: var(--toolbar-color) !important;
  --lwt-toolbar-field-background-color: var(--toolbar-field-bgcolor) !important;
  --lwt-toolbar-field-focus: var(--toolbar-field-bgcolor) !important;
  --toolbar-field-background-color: var(--toolbar-field-bgcolor) !important;
  --toolbar-field-focus-background-color: var(--toolbar-field-bgcolor) !important;
  --urlbar-background-color: var(--toolbar-field-bgcolor) !important;
  --urlbar-box-bgcolor: var(--toolbar-field-bgcolor) !important;
  --urlbar-box-focus-bgcolor: var(--button-bgcolor) !important;
  --urlbar-box-hover-bgcolor: var(--button-hover-bgcolor) !important;
  --autocomplete-popup-background: var(--toolbar-bgcolor) !important;
  --panel-background: var(--toolbar-bgcolor) !important;
  --panel-item-hover-bgcolor: var(--button-hover-bgcolor) !important;
  --panel-item-active-bgcolor: var(--button-hover-bgcolor) !important;
  --button-background-color: var(--button-bgcolor) !important;
  --button-background-color-hover: var(--button-hover-bgcolor) !important;
  --button-background-color-active: var(--button-hover-bgcolor) !important;
  --input-bgcolor: var(--toolbar-field-bgcolor) !important;
  --input-color: var(--toolbar-color) !important;
  --input-border-color: var(--toolbar-field-border-color) !important;
  --menu-color: var(--toolbar-color) !important;
  --menu-background-color: var(--toolbar-bgcolor) !important;
  --menuitem-hover-background-color: var(--button-hover-bgcolor) !important;
}
#urlbar, #urlbar[open], #urlbar[focused], #urlbar[breakout][breakout-extend],
#urlbar-background, #urlbar > .urlbar-background, #urlbar-container,
#urlbar-input-container, .urlbar-input-container, #urlbar-input, .urlbar-input,
#urlbar-wrapper, #searchbar, .searchbar-textbox {
  background-color: var(--toolbar-field-bgcolor) !important;
  background-image: none !important;
  color: var(--toolbar-field-color) !important;
  border-color: var(--toolbar-field-border-color) !important;
}
#urlbar[focused] > #urlbar-background, #urlbar[focused] > .urlbar-background,
#urlbar[focused], #searchbar:focus-within {
  outline-color: var(--toolbar-field-focus-border-color) !important;
  border-color: var(--toolbar-field-focus-border-color) !important;
  box-shadow: none !important;
}
#identity-box, #identity-icon-box, #tracking-protection-icon-container,
#page-action-buttons, .urlbar-page-action, #urlbar-go-button, #urlbar-search-mode-indicator {
  background-color: transparent !important; color: var(--toolbar-color) !important;
}
#identity-icon-box:hover, #tracking-protection-icon-container:hover, .urlbar-page-action:hover,
.urlbarView-button:hover, .subviewbutton:hover:not([disabled]),
menu:hover:not([disabled]), menuitem:hover:not([disabled]) {
  background-color: var(--button-hover-bgcolor) !important; color: var(--toolbar-color) !important;
}
.urlbarView, .urlbarView-body-outer, .urlbarView-body-inner, .search-one-offs,
#urlbar-results, panel::part(content), menupopup::part(content),
.panel-arrowcontent, panelview, .panel-subview-body, .panel-header,
#appMenu-multiView, #downloadsPanel, #unified-extensions-panel,
#customization-container, #customization-palette-container, #sidebar-box,
#sidebar-main, #sidebar-header, #placesToolbar, #placesView, #placesList,
#contentView, #downloadsListBox, #editBookmarkPanel, #notification-popup,
#identity-popup, #protections-popup, dialog, wizard, window:not(#main-window) {
  background-color: var(--toolbar-bgcolor) !important;
  color: var(--toolbar-color) !important;
  border-color: var(--toolbar-field-border-color) !important;
}
.urlbarView-row[selected] .urlbarView-row-inner, .urlbarView-row[selected] {
  background-color: var(--urlbar-view-select-bgcolor) !important;
  color: var(--urlbar-view-select-color) !important;
}
.urlbarView-row[selected] :is(.urlbarView-title,.urlbarView-url,.urlbarView-action,.urlbarView-title-separator) {
  color: var(--urlbar-view-select-color) !important;
}
#nav-bar, #PersonalToolbar, #TabsToolbar, #toolbar-menubar, #browser-bottombox {
  background-color: var(--toolbar-bgcolor) !important; border-color: var(--toolbar-field-border-color) !important;
}
.tabbrowser-tab[selected] .tab-background { background-color: var(--tab-selected-bgcolor) !important; }
.tabbrowser-tab[selected] .tab-label { color: var(--tab-selected-text-color) !important; }
.tabbrowser-tab:not([selected]):hover .tab-background { background-color: var(--button-hover-bgcolor) !important; }
textbox, search-textbox, html|input:not([type=checkbox]):not([type=radio]), html|textarea {
  background-color: var(--toolbar-field-bgcolor) !important; color: var(--toolbar-color) !important;
  border-color: var(--toolbar-field-border-color) !important;
}
""".replace("html|", "")

def chrome(css):
    return css.split("/* WOZT full chrome v2 */")[0].rstrip()+"\n\n"+CHROME

def content(css):
    vals=dict(re.findall(r"(--[\w-]+):\s*(#[0-9a-fA-F]{6})\s*;",css))
    keys={"bg":"--tab-selected-bgcolor","panel":"--toolbar-bgcolor","entry":"--toolbar-field-bgcolor","fg":"--toolbar-color","border":"--toolbar-field-border-color","accent":"--toolbar-field-focus-border-color","button":"--button-bgcolor","hover":"--button-hover-bgcolor","on":"--urlbar-view-select-color"}
    v={k:vals[x] for k,x in keys.items()}
    return _content(v)

def _content(v):
    # Separate template makes replacement deterministic.
    return CONTENT_RE.sub(lambda m:v[m.group(1)], CONTENT_TEMPLATE)

CONTENT_RE=re.compile(r"@([a-z]+)@")
CONTENT_TEMPLATE="""/* WOZT internal Firefox pages only */
@-moz-document url-prefix("about:preferences"), url-prefix("about:addons"), url-prefix("about:downloads"), url-prefix("about:profiles"), url-prefix("about:support"), url-prefix("about:config"), url-prefix("about:logins"), url-prefix("about:privatebrowsing"), url("about:newtab"), url("about:home") {
:root {
 --in-content-page-background: @bg@ !important;
 --in-content-page-color: @fg@ !important;
 --in-content-box-background: @panel@ !important;
 --in-content-box-border-color: @border@ !important;
 --in-content-button-background: @button@ !important;
 --in-content-button-background-hover: @hover@ !important;
 --in-content-primary-button-background: @accent@ !important;
 --in-content-primary-button-text-color: @on@ !important;
 --in-content-link-color: @accent@ !important;
 --background-color-box: @panel@ !important;
 --background-color-canvas: @bg@ !important;
 --text-color: @fg@ !important;
 --border-color: @border@ !important;
 --button-background-color: @button@ !important;
 --button-background-color-hover: @hover@ !important;
 --input-background-color: @entry@ !important;
 --input-color: @fg@ !important;
 --input-border-color: @border@ !important;
 --newtab-background-color: @bg@ !important;
 --newtab-background-color-secondary: @panel@ !important;
 --newtab-text-primary-color: @fg@ !important;
}
body { background-color: @bg@ !important; color: @fg@ !important; }
input:not([type=checkbox]):not([type=radio]):not([type=range]), textarea, select { background-color: @entry@ !important; color: @fg@ !important; border-color: @border@ !important; }
a { color: @accent@ !important; }
}
"""

def gtk(css):
    # Only *_breeze vars: safe to define globally (consumed solely by the
    # breeze-gtk theme). Do NOT alias generic GTK named colors
    # (theme_bg_color, accent_color, popover_bg_color...) — they are stock
    # GTK3/GTK4 names and overriding them clobbers app-level themes.
    return css.split("/* WOZT GTK aliases v2 */")[0].rstrip() + "\n"

GTK="""/* WOZT GTK aliases v2 */
@define-color theme_bg_color @theme_bg_color_breeze;
@define-color theme_fg_color @theme_fg_color_breeze;
@define-color theme_base_color @theme_base_color_breeze;
@define-color theme_text_color @theme_text_color_breeze;
@define-color theme_selected_bg_color @theme_selected_bg_color_breeze;
@define-color theme_selected_fg_color @theme_selected_fg_color_breeze;
@define-color borders @borders_breeze;
@define-color insensitive_fg_color @insensitive_fg_color_breeze;
@define-color accent_bg_color @theme_selected_bg_color_breeze;
@define-color accent_fg_color @theme_selected_fg_color_breeze;
@define-color accent_color @link_color_breeze;
@define-color window_bg_color @theme_bg_color_breeze;
@define-color window_fg_color @theme_fg_color_breeze;
@define-color view_bg_color @theme_base_color_breeze;
@define-color view_fg_color @theme_text_color_breeze;
@define-color headerbar_bg_color @theme_header_background_breeze;
@define-color headerbar_fg_color @theme_header_foreground_breeze;
@define-color headerbar_backdrop_color @theme_header_background_backdrop_breeze;
@define-color headerbar_border_color @borders_breeze;
@define-color sidebar_bg_color @theme_bg_color_breeze;
@define-color sidebar_fg_color @theme_fg_color_breeze;
@define-color sidebar_backdrop_color @theme_unfocused_bg_color_breeze;
@define-color card_bg_color @theme_button_background_normal_breeze;
@define-color card_fg_color @theme_fg_color_breeze;
@define-color popover_bg_color @theme_bg_color_breeze;
@define-color popover_fg_color @theme_fg_color_breeze;
@define-color dialog_bg_color @theme_bg_color_breeze;
@define-color dialog_fg_color @theme_fg_color_breeze;
@define-color destructive_bg_color @error_color_breeze;
@define-color success_color @success_color_breeze;
@define-color warning_color @warning_color_breeze;
@define-color error_color @error_color_breeze;
"""
GTK_WIDGETS="""/* WOZT opt-in widget fallback */
window, dialog, popover contents, menu, .menu, .background { background-color: @theme_bg_color_breeze; color: @theme_fg_color_breeze; }
headerbar, .titlebar, toolbar { background-color: @theme_header_background_breeze; color: @theme_header_foreground_breeze; background-image: none; }
entry, spinbutton, textview text, searchentry { background-color: @theme_base_color_breeze; color: @theme_text_color_breeze; border-color: @borders_breeze; background-image: none; }
button:not(.suggested-action):not(.destructive-action):not(.flat):not(.image-button) { background-color: @theme_button_background_normal_breeze; color: @theme_button_foreground_normal_breeze; border-color: @borders_breeze; background-image: none; }
button:not(.suggested-action):not(.destructive-action):not(.flat):hover { border-color: @theme_button_decoration_hover_breeze; }
entry:focus, spinbutton:focus-within { border-color: @theme_view_active_decoration_color_breeze; }
selection, row:selected { background-color: @theme_selected_bg_color_breeze; color: @theme_selected_fg_color_breeze; }
button:disabled, entry:disabled { color: @insensitive_fg_color_breeze; }
"""
