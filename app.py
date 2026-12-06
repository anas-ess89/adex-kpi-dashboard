"""ADEX Data - Dashboard interactif : Performance de conversion d'une boutique en ligne.
Lancement : streamlit run app.py
"""
import base64
import pathlib
import sys

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from kpi import MONTH_FR, MONTH_ORDER, MONTH_ORDER_FR, by_month, by_traffic, compute_kpis, depth_stages, funnel  # noqa: E402

BLUE, BLUE_L, BLUE_XL, INK, GREY = "#2F6BFF", "#9DBBFF", "#DCE7FF", "#0F1115", "#8A90A2"

st.set_page_config(page_title="ADEX Data - Dashboard KPI", layout="wide", initial_sidebar_state="collapsed")

# ----------------------------------------------------------------------------- style
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stApp { font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif; }
.stApp { background: #EEF0F4; }
header[data-testid="stHeader"], footer, #MainMenu { display: none; }
.block-container { padding: 1.2rem 2rem 1.5rem 2rem; max-width: 1500px; }
[class*="st-key-card"] { background:#fff !important; border:none !important; border-radius:22px !important; padding:10px 14px !important; box-shadow:0 1px 2px rgba(16,24,40,.04); }
span[data-baseweb="tag"] { background:#DCE7FF !important; color:#1B3FA0 !important; border-radius:8px; }
span[data-baseweb="tag"] span[role="presentation"] svg { fill:#1B3FA0 !important; }
.card { background:#fff; border-radius:22px; padding:16px 22px; box-shadow:0 1px 2px rgba(16,24,40,.04); }
.hdr { display:flex; align-items:center; justify-content:space-between; gap:20px; }
.hdr img { height:50px; }
.hdr .ttl { font-size:21px; font-weight:700; color:#0F1115; line-height:1.2; }
.hdr .sub { font-size:12.5px; color:#8A90A2; margin-top:2px; }
.pill { display:inline-block; background:#0F1115; color:#fff; border-radius:999px; padding:8px 16px; font-size:12.5px; font-weight:500; }
.rowlab { font-size:11px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:#8A90A2; margin:2px 0 6px 6px; }
.kpi { position:relative; border-radius:20px; padding:14px 18px; background:#fff; box-shadow:0 1px 2px rgba(16,24,40,.04); height:100%; }
.kpi.vol { padding:12px 18px; }
.kpi.hero { background: linear-gradient(135deg, #2F6BFF 0%, #5C93FF 100%); color:#fff; }
.kpi .nm { font-size:12.5px; font-weight:500; color:#5A6074; padding-right:40px; }
.kpi.hero .nm { color:#E4EDFF; }
.kpi .val { font-size:32px; font-weight:700; letter-spacing:-0.5px; margin:4px 0 4px; color:#0F1115; }
.kpi.vol .val { font-size:26px; }
.kpi.hero .val { color:#fff; }
.kpi .unit { font-size:17px; font-weight:600; margin-left:2px; opacity:.8; }
.kpi .ic { position:absolute; top:12px; right:14px; width:32px; height:32px; border-radius:50%; background:#DCE7FF; color:#2F6BFF; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:14px; }
.kpi .ic.dark { background:#0F1115; color:#fff; }
.kpi.hero .ic { background:#fff; color:#2F6BFF; }
.kpi .ic svg { width:16px; height:16px; stroke:currentColor; fill:none; stroke-width:2; stroke-linecap:round; stroke-linejoin:round; }
.badge { display:inline-block; border-radius:999px; padding:2px 9px; font-size:11.5px; font-weight:600; }
.b-good { background:#E3F6EA; color:#16A34A; } .b-bad { background:#FDE8E8; color:#E5484D; } .b-neutral { background:#EEF0F4; color:#5A6074; }
.kpi.hero .badge { background: rgba(255,255,255,.22); color:#fff; }
.kpi .ft { font-size:11.5px; color:#8A90A2; margin-top:6px; line-height:1.35; }
.kpi.hero .ft { color:#DCE7FF; }
.ctitle { font-size:15.5px; font-weight:700; color:#2F6BFF; text-align:center; margin:4px 0 0 0; }
.ctitle i { font-weight:500; color:#8A90A2; font-size:13px; }
.csub { font-size:11.5px; color:#8A90A2; text-align:center; margin:0 0 4px 0; }
.flow { padding:6px 4px 0 4px; }
.fr { display:grid; grid-template-columns:1fr 78px; align-items:center; }
.fb { height:50px; display:flex; align-items:center; justify-content:space-between; padding:0 22px; clip-path:polygon(0 0,100% 0,95% 100%,5% 100%); font-size:12.5px; font-weight:500; color:#0F1115; }
.fb.dk { color:#fff; }
.fb .v { font-size:19px; font-weight:700; }
.fb .s { display:block; font-size:10.5px; font-weight:500; opacity:.75; }
.fg { height:24px; display:grid; grid-template-columns:1fr 78px; align-items:center; }
.chip { justify-self:center; background:#fff; color:#1B3FA0; border:1.5px solid #9DBBFF; border-radius:10px; padding:1px 9px; font-size:11.5px; font-weight:700; }
.chipg { display:inline-block; margin:8px 0 0 8px; background:#DCE7FF; color:#1B3FA0; border-radius:10px; padding:3px 12px; font-size:12px; font-weight:700; }
.st-key-card_funnel, .st-key-card_focus, .st-key-card_evol { min-height:430px; }
div[data-baseweb="select"] > div { border-radius:12px; background:#fff; border-color:#E3E6EE; }
label[data-testid="stWidgetLabel"] p { font-size:12px; color:#8A90A2; font-weight:500; }
button[kind="secondary"] { border-radius:999px; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load():
    return pd.read_csv(ROOT / "data" / "online_shoppers_clean.csv")


df_all = load()
base = compute_kpis(df_all)
logo64 = base64.b64encode((ROOT / "assets" / "logo_adex.png").read_bytes()).decode()
fmt = lambda n: f"{int(n):,}".replace(",", " ")
dec = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")

months_present = [m for m in MONTH_ORDER if m in set(df_all.Month)]
fr_list = [MONTH_FR[m] for m in months_present]
fr2en = {v: k for k, v in MONTH_FR.items()}
visitor_opts = ["Nouveau visiteur", "Visiteur récurrent", "Autre"]
source_opts = list(df_all.groupby("TrafficSource").size().sort_values(ascending=False).index)

# ----------------------------------------------------------------------------- en-tête
st.markdown(f"""
<div class="card hdr">
  <div style="display:flex;align-items:center;gap:22px;">
    <img src="data:image/png;base64,{logo64}" alt="ADEX Data">
    <div><div class="ttl">Overview · Performance de conversion d'une boutique en ligne</div>
    <div class="sub">Objectif suivi : convertir davantage de sessions en achats · {fmt(base['sessions'])} sessions · source UCI « Online Shoppers Purchasing Intention »</div></div>
  </div>
  <div><span class="pill">Période : {MONTH_FR[months_present[0]]} → {MONTH_FR[months_present[-1]]} · 10 mois (sans janv. ni avr.)</span></div>
</div>
""", unsafe_allow_html=True)
st.write("")

# ----------------------------------------------------------------------------- filtres
defaults = {"f_period": (fr_list[0], fr_list[-1]), "f_visitor": [], "f_source": [], "f_day": "Tous"}


def reset_filters():
    for key, val in defaults.items():
        st.session_state[key] = val


with st.container(border=True, key="card_filters"):
    f1, f2, f3, f4, f5 = st.columns([1.8, 2.2, 2.2, 2.1, 1.0], vertical_alignment="bottom")
    f1.select_slider("Période (mois)", options=fr_list, value=(fr_list[0], fr_list[-1]), key="f_period")
    with f2:
        st.pills("Type de visiteur (aucun choix = tous)", visitor_opts, selection_mode="multi", key="f_visitor")
    f3.multiselect("Source de trafic", source_opts, key="f_source", placeholder="Toutes les sources")
    with f4:
        st.segmented_control("Jour", ["Tous", "Semaine", "Week-end"], default="Tous", key="f_day")
    with f5:
        with st.popover("Cibles"):
            st.caption("Optionnel. Aucune cible n'est imposée par le dataset : 0 = non définie.")
            tg_conv = st.number_input("Conversion ≥ (%)", 0.0, 100.0, 0.0, 0.5)
            tg_bounce = st.number_input("Rebond ≤ (%)", 0.0, 100.0, 0.0, 0.5)
            tg_int = st.number_input("Accès intention forte ≥ (%)", 0.0, 100.0, 0.0, 0.5)
            tg_aband = st.number_input("Abandon intention forte ≤ (%)", 0.0, 100.0, 0.0, 0.5)
            tg_new = st.number_input("Conversion nouveaux ≥ (%)", 0.0, 100.0, 0.0, 0.5)
        st.button("Réinitialiser", on_click=reset_filters)

period = st.session_state["f_period"]
p0, p1 = (period, period) if isinstance(period, str) else (period[0], period[-1])
sel_m = [fr2en[m] for m in fr_list[fr_list.index(p0): fr_list.index(p1) + 1]]
sel_v = st.session_state["f_visitor"] or visitor_opts
sel_t = st.session_state["f_source"] or source_opts
sel_w = st.session_state["f_day"] or "Tous"

df = df_all[df_all.Month.isin(sel_m) & df_all.VisitorType_FR.isin(sel_v) & df_all.TrafficSource.isin(sel_t)]
if sel_w != "Tous":
    df = df[df.weekend_label == sel_w]
st.markdown(f'<div class="csub" style="text-align:left;margin:6px 0 8px 8px;">{fmt(len(df))} sessions sélectionnées sur {fmt(len(df_all))}</div>', unsafe_allow_html=True)
if df.empty:
    st.warning("Aucune session ne correspond aux filtres sélectionnés.")
    st.stop()
k = compute_kpis(df)
lost = int(df.high_intent_abandon.sum())
n_bounce = int(df.is_bounce.sum())

# ----------------------------------------------------------------------------- cartes KPI (2 rangées)
ICONS = {
    "cart": '<circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.7 13.4a2 2 0 0 0 2 1.6h9.7a2 2 0 0 0 2-1.6L23 6H6"/>',
    "page": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "down": '<path d="M23 18l-9.5-9.5-5 5L1 6"/><path d="M17 18h6v-6"/>',
    "user": '<path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><path d="M20 8v6M23 11h-6"/>',
}


def vcard(name, value, foot, icon):
    return (f'<div class="kpi vol"><div class="nm">{name}</div><div class="ic dark"><svg viewBox="0 0 24 24">{ICONS[icon]}</svg></div>'
            f'<div class="val">{fmt(value)}</div><div class="ft">{foot}</div></div>')


def kcard(name, value, ref, higher_better, target, hero=False):
    cls_hero = "hero" if hero else ""
    if value != value:
        return f'<div class="kpi {cls_hero}"><div class="nm">{name}</div><div class="val">n/a</div><div class="ft">Aucune session dans ce périmètre</div></div>'
    if target and target > 0:
        ok = value >= target if higher_better else value <= target
        badge = f'<span class="badge {"b-good" if ok else "b-bad"}">{"Cible atteinte" if ok else "Cible non atteinte"}</span>'
        foot = f'Cible : {"≥" if higher_better else "≤"} {dec(target)} %'
    else:
        d = value - ref
        good = (d >= 0) == higher_better
        cls = "b-neutral" if abs(d) < 0.05 else ("b-good" if good else "b-bad")
        arrow = "▲" if d > 0 else ("▼" if d < 0 else "•")
        badge = f'<span class="badge {cls}">{arrow} {dec(abs(d))} pt vs global</span>'
        foot = f'Cible : non définie · réf. globale {dec(ref)} %'
    return (f'<div class="kpi {cls_hero}"><div class="nm">{name}</div><div class="ic">%</div>'
            f'<div class="val">{dec(value)}<span class="unit">%</span></div>{badge}<div class="ft">{foot}</div></div>')


st.markdown('<div class="rowlab">Volumes (numérateurs des KPI)</div>', unsafe_allow_html=True)
v = st.columns(5)
v[0].markdown(vcard("Sessions avec achat", k["purchases"], f"sur {fmt(k['sessions'])} sessions", "cart"), unsafe_allow_html=True)
v[1].markdown(vcard("Sessions à page unique", n_bounce, f"sur {fmt(k['sessions'])} sessions", "page"), unsafe_allow_html=True)
v[2].markdown(vcard("Sessions à intention forte", k["hi_sessions"], f"sur {fmt(k['sessions'])} sessions (PageValues &gt; 0)", "target"), unsafe_allow_html=True)
v[3].markdown(vcard("Sessions perdues à intention forte", lost, f"sur {fmt(k['hi_sessions'])} à intention forte", "down"), unsafe_allow_html=True)
v[4].markdown(vcard("Sessions de nouveaux visiteurs", k["new_sessions"], f"sur {fmt(k['sessions'])} sessions", "user"), unsafe_allow_html=True)

st.markdown('<div class="rowlab" style="margin-top:12px;">KPI (taux)</div>', unsafe_allow_html=True)
r = st.columns(5)
r[0].markdown(kcard("Taux de conversion", k["conversion"], base["conversion"], True, tg_conv, True), unsafe_allow_html=True)
r[1].markdown(kcard("Taux de rebond (page unique)", k["bounce"], base["bounce"], False, tg_bounce), unsafe_allow_html=True)
r[2].markdown(kcard("Accès à l'intention forte", k["intent_access"], base["intent_access"], True, tg_int), unsafe_allow_html=True)
r[3].markdown(kcard("Abandon à intention forte", k["hi_abandon"], base["hi_abandon"], False, tg_aband), unsafe_allow_html=True)
r[4].markdown(kcard("Conversion nouveaux visiteurs", k["new_conversion"], base["new_conversion"], True, tg_new), unsafe_allow_html=True)
st.write("")


# ----------------------------------------------------------------------------- graphiques
def nice_step(vmax, n=5):
    raw = max(vmax, 1) / n
    mag = 10 ** (len(str(int(raw))) - 1)
    for m_ in (1, 2, 2.5, 5, 10):
        if raw <= m_ * mag:
            return m_ * mag
    return 10 * mag


def flow_html(labels, values, subs):
    shades = ["#DCE7FF", "#BFD3FF", "#9DBBFF", "#2F6BFF"]
    out = ['<div class="flow">']
    for i, (lab, val, sub) in enumerate(zip(labels, values, subs)):
        dk = " dk" if i == 3 else ""
        subhtml = f'<span class="s">{sub}</span>' if sub else ""
        out.append(f'<div class="fr"><div class="fb{dk}" style="background:{shades[min(i, 3)]}"><span>{lab}{subhtml}</span><span class="v">{fmt(val)}</span></div><div></div></div>')
        if i < len(values) - 1:
            rate = f"{dec(values[i + 1] / val * 100)} %" if val else "n/a"
            out.append(f'<div class="fg"><div></div><div class="chip">{rate}</div></div>')
    out.append("</div>")
    return "".join(out)


LAYOUT = dict(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10),
              font=dict(family="Inter, sans-serif", size=12, color="#5A6074"), height=330, showlegend=False)

g1, g2, g3 = st.columns([1, 1, 1.15])
with g1:
    with st.container(border=True, key="card_funnel"):
        st.markdown('<div class="ctitle">Entonnoir de conversion <i>(en sessions)</i></div><div class="csub">Pastilles = taux de passage vers l\'étape suivante</div>', unsafe_allow_html=True)
        f = funnel(df)
        labels = ["Sessions", "Sessions engagées (≥ 2 pages)", "Intention forte (PageValues &gt; 0)", "Achats (parmi intention forte)"]
        npv = int(((df.PageValues == 0) & (df.Revenue == 1)).sum())
        st.markdown(flow_html(labels, list(f["Sessions"]), [""] * 4)
                    + f'<div class="chipg">Sessions → achats : {dec(k["conversion"])} %</div>'
                    + f'<div class="csub" style="text-align:left;margin:6px 0 4px 8px;">{npv} achats sans signal PageValues sont hors entonnoir (proxy).</div>',
                    unsafe_allow_html=True)
with g2:
    with st.container(border=True, key="card_focus"):
        st.markdown('<div class="ctitle">Focus – Navigation produit <i>(en sessions)</i></div><div class="csub">Profondeur de navigation (le dataset ne contient pas d\'étapes de paiement)</div>', unsafe_allow_html=True)
        ds = depth_stages(df)
        subs = [f"{dec(c)} % achètent" if c == c else "" for c in ds["conversion"]]
        labs = [f"{i + 1} · {name}" for i, name in enumerate(ds["Étape"])]
        st.markdown(flow_html(labs, list(ds["Sessions"]), subs), unsafe_allow_html=True)
with g3:
    with st.container(border=True, key="card_evol"):
        st.markdown('<div class="ctitle">Évolution : sessions – intention forte – achats</div><div class="csub">Axe gauche : sessions · axe droit : intention forte et achats</div>', unsafe_allow_html=True)
        m = by_month(df)
        fig = go.Figure()
        fig.add_scatter(x=m.Mois, y=m.sessions, name="Sessions", mode="lines+markers", line=dict(color=BLUE, width=3), marker=dict(size=7),
                        hovertemplate="%{y:,} sessions<extra></extra>")
        fig.add_scatter(x=m.Mois, y=m.intention, name="Intention forte", mode="lines+markers", yaxis="y2", line=dict(color=BLUE_L, width=3), marker=dict(size=7),
                        hovertemplate="%{y:,} à intention forte<extra></extra>")
        fig.add_scatter(x=m.Mois, y=m.achats, name="Achats", mode="lines+markers", yaxis="y2", line=dict(color=INK, width=2.5, dash="dot"), marker=dict(size=7, color=INK),
                        hovertemplate="%{y:,} achats<extra></extra>")
        fig.update_layout(**{**LAYOUT, "showlegend": True, "legend": dict(orientation="h", y=-0.12, x=0.5, xanchor="center"), "height": 340},
                          xaxis=dict(categoryorder="array", categoryarray=MONTH_ORDER_FR, showgrid=True, gridcolor="#EEF0F4"),
                          yaxis=dict(showgrid=True, gridcolor="#EEF0F4", rangemode="tozero", tickmode="linear", tick0=0, dtick=nice_step(m.sessions.max())),
                          yaxis2=dict(overlaying="y", side="right", showgrid=False, rangemode="tozero", tickmode="linear", tick0=0,
                                      dtick=nice_step(max(m.intention.max(), m.achats.max()))), hovermode="x unified")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

st.write("")
h1, h2 = st.columns([1.5, 1])
with h1:
    with st.container(border=True, key="card_traffic"):
        st.markdown('<div class="ctitle">Conversion par source de trafic</div><div class="csub">8 sources les plus volumineuses du périmètre filtré · pointillé : conversion moyenne</div>', unsafe_allow_html=True)
        t = by_traffic(df, 8).sort_values("conversion")
        fig = go.Figure(go.Bar(y=list(t.TrafficSource), x=t.conversion, orientation="h",
                               marker_color=[BLUE if c >= k["conversion"] else BLUE_L for c in t.conversion],
                               text=[f"{c:.1f} %  ({fmt(n)} s.)" for c, n in zip(t.conversion, t.sessions)],
                               textposition="outside", cliponaxis=False, hovertemplate="%{y}<br>%{x:.1f} %<extra></extra>"))
        fig.add_vline(x=k["conversion"], line_dash="dot", line_color=GREY)
        fig.update_layout(**{**LAYOUT, "height": 340, "margin": dict(l=10, r=100, t=10, b=10)},
                          xaxis=dict(showgrid=True, gridcolor="#EEF0F4", ticksuffix=" %"), yaxis=dict(showgrid=False))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
with h2:
    with st.container(border=True, key="card_visitor"):
        st.markdown('<div class="ctitle">Nouveaux vs récurrents</div><div class="csub">Conversion et abandon à intention forte (%)</div>', unsafe_allow_html=True)
        rows = []
        for name, g in df.groupby("VisitorType_FR"):
            hi_g = g[g.high_intent == 1]
            rows.append((name, g.Revenue.mean() * 100, hi_g.high_intent_abandon.mean() * 100 if len(hi_g) else float("nan")))
        vv = pd.DataFrame(rows, columns=["seg", "conv", "aband"])
        fig = go.Figure()
        fig.add_bar(x=vv.seg, y=vv.conv, name="Conversion", marker_color=BLUE, text=[f"{a:.1f}" for a in vv.conv], textposition="outside")
        fig.add_bar(x=vv.seg, y=vv.aband, name="Abandon intention forte", marker_color=BLUE_L,
                    text=[f"{a:.1f}" if a == a else "n/a" for a in vv.aband], textposition="outside")
        fig.update_layout(**{**LAYOUT, "showlegend": True, "legend": dict(orientation="h", y=1.1, x=0.5, xanchor="center"), "barmode": "group", "height": 340},
                          yaxis=dict(showgrid=True, gridcolor="#EEF0F4", ticksuffix=" %", range=[0, 75]), xaxis=dict(showgrid=False))
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
