"""Write the Voltzeno layer into the Horizon copy: asset CSS, one line in theme.liquid, theme settings. Idempotent."""
import json, pathlib, re
from build_css import build, COLORS, rgb_triplets

HERE = pathlib.Path(__file__).parent
THEME = HERE / "horizon"

HORIZON = """
/* ---- Horizon bindings ---- */
:root, :root[data-vz-theme] {
  --color-background: var(--vz-bg);
  --color-foreground: var(--vz-text);
  --color-border: var(--vz-text);
  --color-primary-button-background: var(--vz-accent);
  --color-primary-button-text: var(--vz-on-accent);
  --color-primary-button-border: var(--vz-accent);
  --color-primary-button-hover-background: var(--vz-accent-hover);
  --color-primary-button-hover-text: var(--vz-on-accent);
  --color-primary-button-hover-border: var(--vz-accent-hover);
  --color-secondary-button-background: var(--vz-glass);
  --color-secondary-button-text: var(--vz-text);
  --color-secondary-button-border: var(--vz-border-strong);
  --color-secondary-button-hover-text: var(--vz-text);
  --color-input-background: var(--vz-surface-raised);
  --color-input-text: var(--vz-text);
  --color-input-border: var(--vz-border-strong);
  --color-variant-background: var(--vz-surface-raised);
  --color-variant-text: var(--vz-text);
  --color-variant-border: var(--vz-border-strong);
  --color-selected-variant-background: var(--vz-solid);
  --color-selected-variant-text: var(--vz-on-solid);
  --color-selected-variant-border: var(--vz-solid);
}
body { color: var(--vz-text); background-color: var(--vz-bg); }

/* ---- Glass: header, secondary buttons, drawers ---- */
.header__row--top {
  background: color-mix(in srgb, var(--vz-glass) GLASS%, transparent) !important;
  -webkit-backdrop-filter: blur(16px) saturate(160%);
  backdrop-filter: blur(16px) saturate(160%);
}
.button-secondary {
  background: color-mix(in srgb, var(--vz-glass) GLASS%, transparent);
  -webkit-backdrop-filter: blur(16px) saturate(160%);
  backdrop-filter: blur(16px) saturate(160%);
}
.theme-drawer__dialog {
  background: color-mix(in srgb, var(--vz-glass) 92%, transparent);
  color: var(--vz-text);
  -webkit-backdrop-filter: blur(24px) saturate(160%);
  backdrop-filter: blur(24px) saturate(160%);
}
@media (prefers-reduced-transparency: reduce) {
  .header__row--top, .button-secondary, .theme-drawer__dialog {
    background: var(--vz-glass) !important; -webkit-backdrop-filter: none; backdrop-filter: none;
  }
}
"""

DARK_VARS = """
  --color: var(--vz-text); --color-background: var(--vz-bg); --color-foreground: var(--vz-text); --color-border: var(--vz-text);
  --color-rgb: 244 246 250; --color-background-rgb: 11 13 18; --color-foreground-rgb: 244 246 250; --color-border-rgb: 244 246 250;
  --color-input-background: var(--vz-surface-raised); --color-input-text: var(--vz-text); --color-input-border: var(--vz-border-strong);
  --color-primary-button-background: var(--vz-accent); --color-primary-button-text: var(--vz-on-accent);
  --color-secondary-button-background: var(--vz-glass); --color-secondary-button-text: var(--vz-text); --color-secondary-button-border: var(--vz-border-strong);
  --color-variant-background: var(--vz-surface-raised); --color-variant-text: var(--vz-text); --color-variant-border: var(--vz-border-strong);
  --color-selected-variant-background: var(--vz-solid); --color-selected-variant-text: var(--vz-on-solid);
"""

def dark_sections():
    """Horizon gives every section its own colour class, so dark mode has to override those too."""
    out = ["", "/* ---- Dark mode inside Horizon's per-section colour classes ---- */"]
    for root, media in ((':root:not([data-vz-theme="light"])', "@media (prefers-color-scheme: dark)"),
                        (':root[data-vz-theme="dark"]', None)):
        body = "".join(line + "\n" for line in (
            f'{root} [class*="color-"], {root} [class*="color-"] .text-block {{{DARK_VARS}}}',
            f'{root} [class*="color-"] {{ color: var(--vz-text); }}',
            f'{root} #header-component {{ --color-background-top-row: var(--vz-bg) !important; '
            f'--color-background-bottom-row: var(--vz-bg) !important; }}',
            f'{root} .header__underlay {{ background: var(--vz-bg) !important; }}',
            f'{root} .shopify-section-group-footer-group * {{ color: var(--vz-text-muted) !important; }}',
            f'{root} input::placeholder {{ color: var(--vz-text-muted) !important; opacity: 1; }}'))
        out.append(media + " {\n" + body + "}" if media else body)
    return "\n".join(out)

LAYOUT = """
/* ---- Voltzeno home sections ---- */
.vz-wrap { grid-column: 1 / -1; width: min(1312px, 100% - 32px); margin-inline: auto; }
.vz-block { padding-block: 32px; }
.vz-block h2 { margin-block: 0 24px; }
.vz-hero { display: grid; gap: 24px; padding-block: 32px; align-items: center; }
.vz-hero__title { font-size: clamp(36px, 6vw, 56px); margin: 0 0 16px; }
.vz-hero__media { display: block; aspect-ratio: 1; max-width: 560px; width: 100%; justify-self: end; }
.vz-hero__media img, .vz-media img { width: 100%; height: 100%; object-fit: cover; }
.vz-hero__media img { border-radius: var(--vz-radius-xl); }
@media (min-width: 750px) { .vz-hero { grid-template-columns: 1fr 1fr; } }
.vz-actions { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 24px; }
.vz-actions .button { min-height: 48px; display: inline-flex; align-items: center; }
.vz-muted { color: var(--vz-text-muted); }
.vz-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; list-style: none; margin: 0; padding: 0; }
@media (min-width: 990px) { .vz-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 24px; } }
.vz-tile { display: flex; flex-direction: column; gap: 4px; color: var(--vz-text); text-decoration: none; }
.vz-media { position: relative; display: block; aspect-ratio: 1; border-radius: var(--vz-radius-lg); overflow: hidden; background: var(--vz-media); margin-bottom: 8px; }
.vz-tile__name { font-weight: 600; }
.vz-badge { position: absolute; top: 12px; left: 12px; padding: 4px 10px; border-radius: 999px; background: var(--vz-surface-raised); color: var(--vz-text); font-size: 14px; font-weight: 600; }
.vz-badge--sale { background: var(--vz-accent); color: var(--vz-on-accent); }

.policy-list-trigger { min-height: 24px; }

/* ---- Floating glass header ---- */
.header__underlay, .header__underlay-open, .header__underlay-closed { display: none; }
#header-component .header__row--top { box-sizing: border-box; width: calc(100% - 24px) !important; margin: 8px 12px; border-radius: 999px; border: 1px solid var(--vz-border); box-shadow: 0 10px 30px rgb(5 8 20 / 12%); }
"""

SETTINGS = {
    "page_background_color": "#FFFFFF", "page_text_color": "#0B0D12", "type_size_paragraph": "16",
    "palette_primary_button_background": "#C8FF3D", "palette_primary_button_text": "#0B0D12",
    "palette_primary_button_border": "#C8FF3D",
    "palette_secondary_button_background": "#FFFFFF", "palette_secondary_button_text": "#0B0D12",
    "palette_secondary_button_border": "#767D8C",
    "palette_input_background": "#FFFFFF", "palette_input_text": "#0B0D12", "palette_input_border": "#767D8C",
    "inputs_border_radius": 14,
    "badge_sale_background_color": "#C8FF3D", "badge_sale_text_color": "#0B0D12",
    "badge_sold_out_background_color": "#FFFFFF", "badge_sold_out_text_color": "#0B0D12",
}
PILL_SETTINGS = ("button_border_radius_primary", "button_border_radius_secondary", "pills_border_radius")

def load(path):
    raw = path.read_text(encoding="utf-8")
    head = re.match(r"\s*/\*.*?\*/\s*", raw, re.S)
    prefix = head.group(0) if head else ""
    return prefix, json.loads(raw[len(prefix):])

def main():
    css = build() + rgb_triplets() + HORIZON.replace("GLASS", "85") + dark_sections() + LAYOUT
    assert css.count("{") == css.count("}")
    (THEME / "assets" / "voltzeno.css").write_text(css, encoding="utf-8")

    layout = THEME / "layout" / "theme.liquid"
    text = layout.read_text(encoding="utf-8")
    tag = "{{ 'voltzeno.css' | asset_url | stylesheet_tag }}"
    if tag not in text:
        assert text.count("</head>") == 1
        text = text.replace("</head>", f"  {tag}\n  </head>")
        layout.write_text(text, encoding="utf-8")

    _, schema = load(THEME / "config" / "settings_schema.json")
    ranges = {s["id"]: s for g in schema for s in g.get("settings", []) if s.get("type") == "range"}
    data_path = THEME / "config" / "settings_data.json"
    prefix, data = load(data_path)
    current = data["current"]
    current.update(SETTINGS)
    for key in PILL_SETTINGS:
        current[key] = ranges[key]["max"]
    data_path.write_text(prefix + json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("PASSED: css", len(css), "bytes; settings", len(SETTINGS) + len(PILL_SETTINGS))

if __name__ == "__main__":
    main()
