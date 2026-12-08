"""Single source of Voltzeno design tokens. Run: writes tokens.json and asserts WCAG 2.2 AA contrast."""
import json, pathlib

#           name           light      dark
COLORS = [
    ("bg",             "#FFFFFF", "#0B0D12"),
    ("surface",        "#F5F6F8", "#141821"),
    ("surface-raised", "#FFFFFF", "#1C212C"),
    ("media",          "#EAF0FF", "#E4EAF8"),  # product photos are shot on pale blue in both themes
    ("text",           "#0B0D12", "#F4F6FA"),
    ("text-muted",     "#545A68", "#A8AEBD"),
    ("on-media",       "#0B0D12", "#0B0D12"),
    ("border",         "#E3E5EA", "#2A303D"),
    ("border-strong",  "#767D8C", "#6B7385"),
    ("accent",         "#C8FF3D", "#C8FF3D"),
    ("accent-hover",   "#B4EB2B", "#D7FF70"),
    ("on-accent",      "#0B0D12", "#0B0D12"),
    ("solid",          "#0B0D12", "#F4F6FA"),
    ("solid-hover",    "#262A35", "#D6DAE4"),
    ("on-solid",       "#FFFFFF", "#0B0D12"),
    ("link",           "#2B4FD8", "#8FA8FF"),
    ("focus",          "#2B4FD8", "#C8FF3D"),
    ("danger",         "#B3261E", "#FF8A80"),
    ("success",        "#1E7A45", "#6FD99A"),
    ("glass",          "#FFFFFF", "#161A24"),  # used at GLASS_OPACITY over blur
]
GLASS_OPACITY = 0.85
SPACE = [4, 8, 12, 16, 24, 32, 48, 64]
RADIUS = {"sm": 8, "md": 14, "lg": 20, "xl": 28, "pill": 999}
#       name       size  weight       line %
TYPE = [("display", 56, "Bold", 108), ("display-sm", 36, "Bold", 112), ("h1", 40, "Bold", 112),
        ("h2", 32, "Bold", 116), ("h3", 24, "Semi Bold", 125), ("title", 18, "Semi Bold", 135),
        ("body", 16, "Regular", 150), ("body-sm", 14, "Regular", 145), ("label", 14, "Semi Bold", 130)]

def rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]

def lum(c):
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def ratio(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)

def check():
    failed, worst = [], {}
    for idx, theme in ((1, "light"), (2, "dark")):
        c = {row[0]: rgb(row[idx]) for row in COLORS}
        pairs = [(t, bg, 4.5) for t in ("text", "text-muted", "link", "danger", "success")
                 for bg in ("bg", "surface", "surface-raised")]
        pairs += [("on-media", "media", 4.5), ("on-accent", "accent", 4.5), ("on-accent", "accent-hover", 4.5),
                  ("on-solid", "solid", 4.5), ("on-solid", "solid-hover", 4.5)]
        pairs += [(t, bg, 3.0) for t in ("border-strong", "focus") for bg in ("bg", "surface", "surface-raised")]
        for fg, bg, need in pairs:
            r = ratio(c[fg], c[bg])
            if r < need:
                failed.append(f"{theme} {fg}/{bg} {r:.2f} < {need}")
        # worst case behind glass: pure black or pure white content scrolling under it
        for under in ([0, 0, 0], [1, 1, 1]):
            mix = [GLASS_OPACITY * g + (1 - GLASS_OPACITY) * u for g, u in zip(c["glass"], under)]
            for fg in ("text", "text-muted"):
                r = ratio(c[fg], mix)
                worst[theme] = min(worst.get(theme, 99), r)
                if r < 4.5:
                    failed.append(f"{theme} {fg} on glass over {under[0]} {r:.2f} < 4.5")
    return failed, worst

if __name__ == "__main__":
    failed, worst = check()
    print("worst glass contrast:", {k: round(v, 2) for k, v in worst.items()})
    assert not failed, "\n".join(failed)
    out = pathlib.Path(__file__).with_name("tokens.json")
    out.write_text(json.dumps({"colors": COLORS, "glassOpacity": GLASS_OPACITY, "space": SPACE,
                               "radius": RADIUS, "type": TYPE}), encoding="utf-8")
    print("PASSED, wrote", out.name)
