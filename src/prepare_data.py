"""ADEX - Phase 2 : nettoyage et preparation.
Conserve l'original (data/online_shoppers_intention_ORIGINAL.csv) et produit data/online_shoppers_clean.csv.
"""
import json
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "online_shoppers_intention_ORIGINAL.csv"
OUT = ROOT / "data" / "online_shoppers_clean.csv"

MONTH_MAP = {"Feb": "Feb", "Mar": "Mar", "May": "May", "June": "Jun", "Jul": "Jul",
             "Aug": "Aug", "Sep": "Sep", "Oct": "Oct", "Nov": "Nov", "Dec": "Dec"}
MONTH_NUM = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6, "Jul": 7,
             "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
VISITOR_FR = {"New_Visitor": "Nouveau visiteur", "Returning_Visitor": "Visiteur récurrent", "Other": "Autre"}


def prepare(raw: pd.DataFrame):
    df = raw.copy()
    log = {"rows_raw": len(df), "cols_raw": df.shape[1], "missing_total": int(df.isna().sum().sum())}

    # 1. Doublons : signales, NON supprimes (aucun identifiant de session -> pas de preuve de vrai doublon)
    df["is_duplicate_flag"] = df.duplicated(keep="first")
    dup = df[df["is_duplicate_flag"]]
    log["duplicates_flagged"] = int(len(dup))
    log["duplicates_single_page_zero_duration"] = int(
        ((dup[["Administrative", "Informational", "ProductRelated"]].sum(axis=1) <= 1) &
         (dup[["Administrative_Duration", "Informational_Duration", "ProductRelated_Duration"]].sum(axis=1) == 0)).sum())

    # 2. Types et libelles
    df["Month"] = df["Month"].map(MONTH_MAP)
    df["month_num"] = df["Month"].map(MONTH_NUM).astype(int)
    df["Revenue"] = df["Revenue"].astype(int)
    df["Weekend"] = df["Weekend"].astype(bool)
    for c in ["OperatingSystems", "Browser", "Region", "TrafficType"]:
        df[c] = df[c].astype(int)
    df["VisitorType_FR"] = df["VisitorType"].map(VISITOR_FR)
    # Table de correspondance des sources (documentation fournie par l'etudiant, absente de la fiche UCI)
    labels = pd.read_csv(ROOT / "data" / "traffic_labels.csv").set_index("TrafficType")["TrafficSource"]
    df["TrafficSource"] = df["TrafficType"].map(labels).fillna("Source " + df["TrafficType"].astype(str))

    # 3. Variables derivees
    df["total_pages"] = df[["Administrative", "Informational", "ProductRelated"]].sum(axis=1)
    df["total_duration_s"] = df[["Administrative_Duration", "Informational_Duration",
                                 "ProductRelated_Duration"]].sum(axis=1)
    df["is_bounce"] = (df["total_pages"] == 1).astype(int)          # session a page unique
    df["is_engaged"] = (df["total_pages"] >= 2).astype(int)
    df["high_intent"] = (df["PageValues"] > 0).astype(int)          # proxy d'intention forte
    df["high_intent_abandon"] = ((df["PageValues"] > 0) & (df["Revenue"] == 0)).astype(int)
    df["weekend_label"] = np.where(df["Weekend"], "Week-end", "Semaine")

    # 4. Drapeaux d'incoherence (aucune correction)
    df["flag_zero_pages"] = df["total_pages"] == 0
    df["flag_exit_lt_bounce"] = df["ExitRates"] < df["BounceRates"]

    # 5. Valeurs aberrantes (Q3 + 3*IQR) signalees, conservees
    for c in ["ProductRelated", "ProductRelated_Duration"]:
        q1, q3 = df[c].quantile([.25, .75])
        df[f"outlier_{c}"] = df[c] > q3 + 3 * (q3 - q1)
        log[f"outliers_{c}"] = int(df[f"outlier_{c}"].sum())

    log["flag_zero_pages"] = int(df.flag_zero_pages.sum())
    log["flag_exit_lt_bounce"] = int(df.flag_exit_lt_bounce.sum())
    log["rows_clean"] = len(df)
    log["cols_clean"] = df.shape[1]
    return df, log


if __name__ == "__main__":
    raw = pd.read_csv(RAW)
    df, log = prepare(raw)
    df.to_csv(OUT, index=False)
    (ROOT / "docs" / "cleaning_log.json").write_text(json.dumps(log, indent=2))
    print(json.dumps(log, indent=2))
