"""Calcul des KPI ADEX - source unique utilisee par le dashboard ET le rapport."""
import json, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
MONTH_ORDER = ["Feb", "Mar", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH_FR = {"Feb": "Févr.", "Mar": "Mars", "May": "Mai", "Jun": "Juin", "Jul": "Juil.", "Aug": "Août", "Sep": "Sept.", "Oct": "Oct.", "Nov": "Nov.", "Dec": "Déc."}
MONTH_ORDER_FR = [MONTH_FR[m] for m in MONTH_ORDER]

def _pct(n, d):
    return (n / d * 100) if d else float("nan")

def compute_kpis(df: pd.DataFrame) -> dict:
    n = len(df)
    new = df[df.VisitorType == "New_Visitor"]
    hi = df[df.high_intent == 1]
    return {
        "sessions": n,
        "purchases": int(df.Revenue.sum()),
        "conversion": _pct(df.Revenue.sum(), n),
        "bounce": _pct(df.is_bounce.sum(), n),
        "hi_sessions": len(hi),
        "hi_abandon": _pct(hi.high_intent_abandon.sum(), len(hi)),
        "intent_access": _pct(len(hi), n),
        "new_sessions": len(new),
        "new_conversion": _pct(new.Revenue.sum(), len(new)),
    }

def funnel(df: pd.DataFrame) -> pd.DataFrame:
    eng = df[df.is_engaged == 1]
    hi = eng[eng.high_intent == 1]
    buy = hi[hi.Revenue == 1]
    return pd.DataFrame({"Étape": ["Sessions", "Sessions engagées (≥ 2 pages)",
                                   "Intention forte (PageValues > 0)", "Achats (parmi intention forte)"],
                         "Sessions": [len(df), len(eng), len(hi), len(buy)]})

def by_month(df):
    g = df.groupby("Month").agg(sessions=("Revenue", "size"), achats=("Revenue", "sum"), intention=("high_intent", "sum")).reindex(MONTH_ORDER).dropna()
    g["conversion"] = g.achats / g.sessions * 100
    g = g.reset_index()
    g["Mois"] = g["Month"].map(MONTH_FR)
    return g

def by_traffic(df, top=8):
    g = df.groupby("TrafficSource").agg(sessions=("Revenue", "size"), achats=("Revenue", "sum"),
                                         bounce=("is_bounce", "mean"), nouveaux=("VisitorType", lambda s: (s == "New_Visitor").mean()))
    g["conversion"] = g.achats / g.sessions * 100
    g["bounce"] *= 100; g["nouveaux"] *= 100
    hi = df[df.high_intent == 1].groupby("TrafficSource").high_intent_abandon.mean() * 100
    g["abandon"] = hi
    return g.sort_values("sessions", ascending=False).head(top).reset_index()

ENG_BINS = [-1, 5, 15, 40, 10**6]
ENG_LABELS = ["0 à 5 pages", "6 à 15 pages", "16 à 40 pages", "plus de 40 pages"]

def by_engagement(df):
    b = pd.cut(df.ProductRelated, ENG_BINS, labels=ENG_LABELS)
    g = df.groupby(b, observed=False).agg(sessions=("Revenue", "size"), achats=("Revenue", "sum")).reset_index()
    g.columns = ["Tranche", "sessions", "achats"]
    g["conversion"] = g.achats / g.sessions.where(g.sessions > 0) * 100
    return g

DEPTH_STEPS = [("Au moins 1 page produit", 1), ("6 pages produit ou plus", 6), ("16 pages produit ou plus", 16), ("41 pages produit ou plus", 41)]

def depth_stages(df):
    """Etapes cumulatives de profondeur de navigation produit (sessions avec >= N pages produit) et conversion associee."""
    rows = []
    for label, n in DEPTH_STEPS:
        g = df[df.ProductRelated >= n]
        rows.append({"Étape": label, "Sessions": len(g), "conversion": g.Revenue.mean() * 100 if len(g) else float("nan")})
    return pd.DataFrame(rows)

def visitor_abandon(df):
    hi = df[df.high_intent == 1]
    a = hi.groupby("VisitorType_FR").high_intent_abandon.mean() * 100
    return a

def by_visitor(df):
    g = df.groupby("VisitorType_FR").agg(sessions=("Revenue", "size"), achats=("Revenue", "sum"))
    g["conversion"] = g.achats / g.sessions * 100
    return g.reset_index()

if __name__ == "__main__":
    df = pd.read_csv(ROOT / "data" / "online_shoppers_clean.csv")
    out = {"kpis": compute_kpis(df), "funnel": funnel(df).to_dict("records"),
           "month": by_month(df).to_dict("records"), "traffic": by_traffic(df, 30).to_dict("records"), "engagement": by_engagement(df).to_dict("records"), "visitor_abandon": visitor_abandon(df).to_dict(),
           "visitor": by_visitor(df).to_dict("records")}
    hi = df[df.high_intent == 1]
    out["extra"] = {"purchases_no_pv": int(((df.PageValues == 0) & (df.Revenue == 1)).sum()),
                    "conv_pv0": df[df.PageValues == 0].Revenue.mean() * 100,
                    "conv_hi": hi.Revenue.mean() * 100, "hi_abandon_n": int(hi.high_intent_abandon.sum()),
                    "bounce_n": int(df.is_bounce.sum()), "conv_bounce": df[df.is_bounce == 1].Revenue.mean() * 100,
                    "conv_weekend": df[df.Weekend].Revenue.mean() * 100, "conv_week": df[~df.Weekend].Revenue.mean() * 100,
                    "conv_special": df[df.SpecialDay > 0].Revenue.mean() * 100, "conv_nospecial": df[df.SpecialDay == 0].Revenue.mean() * 100,
                    "n_special": int((df.SpecialDay > 0).sum()),
                    "conv_dedup": (lambda d: d.Revenue.mean() * 100)(df[~df.is_duplicate_flag]),
                    "bounce_dedup": (lambda d: d.is_bounce.mean() * 100)(df[~df.is_duplicate_flag]),
                    "bounce_rates_mean": df.BounceRates.mean() * 100,
                    "median_dur_buy": df[df.Revenue == 1].total_duration_s.median(), "median_dur_nobuy": df[df.Revenue == 0].total_duration_s.median(),
                    "median_pp_buy": df[df.Revenue == 1].ProductRelated.median(), "median_pp_nobuy": df[df.Revenue == 0].ProductRelated.median()}
    (ROOT / "docs" / "kpi_results.json").write_text(json.dumps(out, indent=2, default=float))
    print(json.dumps(out, indent=1, default=float))
