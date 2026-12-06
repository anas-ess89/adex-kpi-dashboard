"""Graphiques statiques du rapport (matplotlib) - memes chiffres que le dashboard (src/kpi.py)."""
import pathlib, sys
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from kpi import by_month, by_traffic, funnel, MONTH_ORDER_FR
df = pd.read_csv(ROOT / "data" / "online_shoppers_clean.csv")
B, BL, BXL, G = "#2F6BFF", "#9DBBFF", "#DCE7FF", "#8A90A2"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
out = ROOT / "report"; out.mkdir(exist_ok=True)

m = by_month(df); avg = df.Revenue.mean() * 100
fig, ax = plt.subplots(figsize=(7.5, 3.4)); ax.bar(m.Mois, m.sessions, color=BXL); ax.set_ylabel("Sessions")
a2 = ax.twinx(); a2.plot(m.Mois, m.conversion, color=B, marker="o", lw=2.5); a2.axhline(avg, ls=":", color=G)
for x, y in zip(m.Mois, m.conversion): a2.annotate(f"{y:.1f}", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)
a2.set_ylabel("Conversion (%)"); a2.spines["right"].set_visible(True); ax.set_title("Sessions et taux de conversion par mois", loc="left", fontsize=11)
fig.tight_layout(); fig.savefig(out / "fig_mois.png", dpi=200); plt.close()

f = funnel(df); fig, ax = plt.subplots(figsize=(7.5, 2.8))
ax.barh(f["Étape"][::-1], f["Sessions"][::-1], color=[B, "#5C93FF", BL, BXL])
for i, v in enumerate(f["Sessions"][::-1]): ax.text(v + 150, i, f"{v:,} ({v/f.Sessions.iloc[0]*100:.0f} %)".replace(",", " "), va="center", fontsize=8)
ax.set_xlim(0, 15500); ax.set_title("Entonnoir de conversion", loc="left", fontsize=11); fig.tight_layout(); fig.savefig(out / "fig_entonnoir.png", dpi=200); plt.close()

t = by_traffic(df, 8).sort_values("conversion"); fig, ax = plt.subplots(figsize=(7.5, 3.2))
ax.barh(list(t.TrafficSource), t.conversion, color=[B if v >= avg else BL for v in t.conversion]); ax.axvline(avg, ls=":", color=G)
for i, (v, n) in enumerate(zip(t.conversion, t.sessions)): ax.text(v + .3, i, f"{v:.1f} % ({n:,} s.)".replace(",", " "), va="center", fontsize=8)
ax.set_xlim(0, 36); ax.set_title("Conversion par source de trafic (8 plus grosses sources)", loc="left", fontsize=11); fig.tight_layout(); fig.savefig(out / "fig_sources.png", dpi=200); plt.close()

fig, axs = plt.subplots(1, 3, figsize=(7.5, 2.6))
axs[0].hist(df.ProductRelated.clip(upper=150), bins=40, color=BL); axs[0].set_title("Pages produit (tronqué à 150)", fontsize=9)
axs[1].hist((df.ProductRelated_Duration / 60).clip(upper=120), bins=40, color=BL); axs[1].set_title("Durée produit en min (tronqué à 120)", fontsize=9)
axs[2].hist(df.PageValues[df.PageValues > 0].clip(upper=100), bins=40, color=BL); axs[2].set_title("PageValues > 0 (tronqué à 100)", fontsize=9)
fig.tight_layout(); fig.savefig(out / "fig_distrib.png", dpi=200); plt.close()
print("ok")
