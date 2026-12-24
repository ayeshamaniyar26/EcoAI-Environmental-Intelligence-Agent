import streamlit as st

PALETTES = {
    "Light Mode": ["#f3f7f5", "#ffffff", "#006950", "#132f29", "#49645d"],
    "Dark Mode": ["#102320", "#19332f", "#84e5ba", "#f0fffa", "#b2cfc7"],
    "Custom Theme": ["#f1f4fc", "#ffffff", "#414eb0", "#172344", "#495579"],
}


def lum(color):
    rgb = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return sum(
        w * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
        for w, c in zip((0.2126, 0.7152, 0.0722), rgb)
    )


def contrast(a, b):
    x, y = sorted([lum(a), lum(b)])
    return (y + 0.05) / (x + 0.05)


def theme():
    with st.sidebar:
        st.subheader("Workspace")
        mode = st.radio("Appearance", list(PALETTES), key="appearance")
        colors = PALETTES[mode]
        if mode == "Custom Theme":
            colors = [
                st.color_picker(label, c, key="color" + str(i))
                for i, (label, c) in enumerate(
                    zip(
                        ["Background", "Cards", "Accent", "Text", "Secondary text"],
                        colors,
                    )
                )
            ]
            if min(contrast(a, b) for a in colors[:2] for b in colors[2:]) < 4.5:
                st.warning(
                    "Low contrast. Using the default custom palette until all text and accents reach 4.5 to 1."
                )
                colors = PALETTES[mode]
    bg, card, accent, ink, muted = colors
    on = max(["#ffffff", "#000000"], key=lambda c: contrast(c, accent))
    st.html(
        f"""<style>
 .stApp, [data-testid=stSidebar] {{ --bg:{bg};--paper:{card};--ink:{ink};--dim:{muted};--accent:{accent};--on:{on};--line:color-mix(in srgb,var(--dim) 33%,var(--paper)); }}
 """
        + """
 .stApp,header[data-testid=stHeader]{background:var(--bg);color:var(--ink)}
 [data-testid=stSidebar],div[data-testid=stVerticalBlockBorderWrapper],div[data-baseweb=input],input{background:var(--paper)!important;color:var(--ink)!important;-webkit-text-fill-color:var(--ink)}
 [data-testid=stSidebar]{-webkit-text-fill-color:currentColor}
 .stApp :is(h1,h2,h3,p,label,summary,button,[data-testid=stMetricValue]){color:var(--ink)}
 .stApp button[aria-selected=true],.stApp button[aria-selected=true] p,.stApp a,.stApp button:hover p{color:var(--accent)!important}
 [data-baseweb=tab-highlight],:is([data-testid=stBaseButton-primary],[data-testid=stFormSubmitButton] button,button[kind="primaryFormSubmit"]){background:var(--accent)!important;border-color:var(--accent)!important}
 .stApp :is([data-testid=stBaseButton-primary],[data-testid=stFormSubmitButton] button,button[kind="primaryFormSubmit"]) p{color:var(--on)!important}
 .stMainBlockContainer{padding-top:4rem;max-width:1220px}
 .eco{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:18px;color:var(--ink);overflow-wrap:anywhere}
 .eyebrow{font-size:.78rem;font-weight:700;letter-spacing:.11em;text-transform:uppercase;color:var(--accent)}
 .meta{color:var(--dim);font-size:.91rem}
 .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:12px}
 .track{height:8px;border-radius:8px;background:var(--line);margin:6px 0 14px}
 .track div{height:100%;border-radius:8px;background:var(--accent)}
 .eco table{width:100%;min-width:720px;font-size:.92rem;color:var(--ink)}
 .eco td,.eco th{padding:10px;text-align:left;border:0;border-bottom:1px solid var(--line)}
 input::placeholder{color:var(--dim)!important;-webkit-text-fill-color:var(--dim)!important;opacity:1} .eco td:nth-child(3),.eco td:last-child,.eco th{white-space:nowrap} .eco th{color:var(--accent)}
 .eco tr:hover{background:var(--bg)}
 .eco a:hover{text-decoration-thickness:3px}
 .eco strong{display:block;font-size:1.14rem;margin:5px 0}
 .eco mark{background:var(--accent);color:var(--on);border-radius:20px;padding:4px 12px;display:inline-block}
 </style>"""
    )
