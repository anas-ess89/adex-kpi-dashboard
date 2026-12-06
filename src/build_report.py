"""Genere report/ADEX_Rapport_KPI.docx (puis converti en PDF). Chiffres lus dans docs/kpi_results.json."""
import json, pathlib
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "docs" / "kpi_results.json").read_text())
K, X = R["kpis"], R["extra"]
BLUE = RGBColor(0x2F, 0x6B, 0xFF); INK = RGBColor(0x0F, 0x11, 0x15); GREY = RGBColor(0x5A, 0x60, 0x74)
fmt = lambda n: f"{int(n):,}".replace(",", " ")
pc = lambda v, d=1: f"{v:.{d}f} %".replace(".", ",")

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2); sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2)
st = doc.styles
st["Normal"].font.name = "Calibri"; st["Normal"].font.size = Pt(11)
st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st["Normal"].paragraph_format.space_after = Pt(6); st["Normal"].paragraph_format.line_spacing = 1.12
for name, size, before in (("Heading 1", 18, 18), ("Heading 2", 14, 12), ("Heading 3", 12, 8)):
    s = st[name]; s.font.name = "Calibri"; s.font.size = Pt(size); s.font.bold = True
    s.font.color.rgb = BLUE if name != "Heading 3" else INK
    s.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri"); s.element.rPr.rFonts.set(qn("w:ascii"), "Calibri"); s.element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    s.paragraph_format.space_before = Pt(before); s.paragraph_format.space_after = Pt(6); s.paragraph_format.keep_with_next = True


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hexcolor); tcPr.append(sh)


def P(text="", bold=False, italic=False, size=None, color=None, align=None, after=None, style=None):
    p = doc.add_paragraph(style=style)
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    parts = text.split("**")
    for i, t in enumerate(parts):
        if not t: continue
        r = p.add_run(t); r.bold = bold or (i % 2 == 1); r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color
    return p


def B(text):
    p = P(text, style="List Bullet"); p.paragraph_format.space_after = Pt(3); return p


def H(text, lvl=1): return doc.add_heading(text, lvl)


def T(rows, widths, header=True, size=9.5, first_col_bold=False):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr; lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
    for j, w in enumerate(widths): t.columns[j].width = Cm(w)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.0
            parts = str(val).split("**")
            for n, part in enumerate(parts):
                if not part: continue
                r = p.add_run(part); r.font.size = Pt(size)
                r.bold = (header and i == 0) or (n % 2 == 1) or (first_col_bold and j == 0)
                if header and i == 0: r.font.color.rgb = RGBColor(255, 255, 255)
            if header and i == 0: shade(c, "2F6BFF")
            elif i % 2 == 0: shade(c, "F4F6FB")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def FIG(path, caption, w=15.5):
    doc.add_picture(str(path), width=Cm(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    P(caption, italic=True, size=9, color=GREY, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)


def page_number(par):
    r = par.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        r._r.append(e)
    r.font.size = Pt(9)


# --------------------------------------------------------------------- page de garde
doc.add_picture(str(ROOT / "assets" / "logo_adex.png"), width=Cm(7)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.LEFT
for _ in range(3): P("")
P("Mini-cas pratique : explorer les KPI", bold=True, size=30, color=INK, after=4)
P("Catégories, usages et choix selon les objectifs", size=16, color=BLUE, after=18)
P("Performance de conversion d'une boutique en ligne : analyse de 12 330 sessions, sélection de KPI et dashboard interactif ADEX", size=13, color=GREY, after=40)
P("Module : Analyse des données Web", bold=True, after=2)
P("Méthode : Objectif → Question d'analyse → Métrique/KPI → Formule → Cible → Période → Interprétation → Décision", after=2)
P("Dataset : Online Shoppers Purchasing Intention (UCI Machine Learning Repository)", after=2)
P("Livrables associés : dashboard Streamlit (app.py), dataset nettoyé, présentation de 4 diapositives, discours de 5 minutes", after=2)
doc.add_page_break()

H("Sommaire", 1)
for line in ["1. Présentation du contexte", "2. Présentation du dataset", "3. Préparation et nettoyage des données", "4. Méthodologie de sélection des KPI",
             "5. Calculs et résultats", "6. Analyse et interprétation", "7. Présentation du dashboard ADEX", "8. Recommandations et décisions",
             "9. Conclusion", "10. Sources", "Annexe : guide de réponse aux questions du professeur"]:
    P(line, after=2)
P("")
P("Lecture rapide : le rapport documente le raisonnement complet. Tous les chiffres proviennent du même module de calcul (src/kpi.py) que le dashboard : les valeurs affichées dans le dashboard (sans filtre) sont identiques à celles de ce rapport.", italic=True, color=GREY)
doc.add_page_break()

# --------------------------------------------------------------------- 1. contexte
H("1. Présentation du contexte")
H("1.1 Scénario professionnel", 2)
P("Le scénario est déduit des données et non l'inverse. Le dataset décrit des **sessions de navigation sur un site de vente en ligne** : pages consultées par catégorie (administratives, informationnelles, produits), temps passé, indicateurs de rebond et de sortie mesurés par un outil de web analytics, type de visiteur, source de trafic (code), mois, et une variable finale indiquant si la session s'est terminée par un achat (Revenue).")
P("L'entreprise étudiée est donc une **boutique e-commerce** dont le responsable e-commerce dispose uniquement de données de comportement de session, sans données de coût publicitaire ni de montant de commande. Son contexte numérique : le site reçoit du trafic depuis plusieurs sources, avec des visiteurs nouveaux et récurrents, et la direction veut comprendre pourquoi une minorité de sessions seulement se termine par un achat.")
H("1.2 Problématique, objectif et questions d'analyse", 2)
P(f"**Problématique.** Seules {pc(K['conversion'])} des sessions se terminent par un achat ({fmt(K['purchases'])} achats pour {fmt(K['sessions'])} sessions). Où se situent les pertes et quels leviers faut-il tester en priorité ?")
P("**Objectif général.** Améliorer la conversion des sessions en achats.")
P("Questions d'analyse posées par le responsable e-commerce :")
for q in ["Quelle part des sessions se termine par un achat, et ce niveau est-il stable dans le temps ?",
          "Les visiteurs quittent-ils le site immédiatement, avant d'avoir exploré une seconde page ?",
          "Parmi les sessions qui montrent un signal d'intention d'achat, combien n'aboutissent pas ?",
          "Les nouveaux visiteurs, cible de l'acquisition, convertissent-ils autant que les visiteurs récurrents ?",
          "Certaines sources de trafic ou certains mois convertissent-ils nettement mieux que les autres ?"]:
    B(q)

# --------------------------------------------------------------------- 2. dataset
H("2. Présentation du dataset")
H("2.1 Origine et description", 2)
P("Le fichier est le jeu de données **Online Shoppers Purchasing Intention** déposé sur l'UCI Machine Learning Repository (Sakar & Kastro, 2018 ; DOI 10.24432/C5F88Q ; licence CC BY 4.0), associé à l'article de Sakar, Polat, Katircioglu et Kastro (2019, Neural Computing and Applications). D'après la fiche UCI, il contient 12 330 sessions, construites de sorte que chaque session appartienne à un utilisateur différent sur une période d'un an, afin d'éviter un biais lié à une campagne, un jour spécial, un profil d'utilisateur ou une période.")
P(f"**Dimensions :** {fmt(K['sessions'])} lignes (une ligne = une session) × 18 colonnes d'origine. Aucune valeur manquante. Sur 12 330 sessions, 1 908 se terminent par un achat (15,5 %) : la fiche UCI indique 84,5 % de sessions sans achat.")
P("**Point méthodologique majeur.** Parce que l'échantillon a été construit pour l'étude de l'intention d'achat, le taux de conversion de 15,5 % n'est pas nécessairement représentatif du trafic réel d'un site. Il sert ici de base de comparaison interne, pas de référence de marché.", italic=False)
H("2.2 Signification des variables (vérifiée sur les données)", 2)
T([["Variable", "Rôle", "Signification et constat sur les données"],
   ["Administrative, Informational, ProductRelated", "Mesure", "Nombre de pages vues par catégorie de page dans la session (ProductRelated : médiane 18, maximum 705)."],
   ["…_Duration (3 variables)", "Mesure", "Temps passé (secondes) par catégorie. Aucune durée négative ; durée > 0 uniquement si au moins une page de la catégorie."],
   ["BounceRates, ExitRates", "Mesure", "Taux de rebond et de sortie mesurés par l'outil d'analytics pour les pages de la session (moyenne par page, non un indicateur de session). Moyennes : 2,2 % et 4,3 %."],
   ["PageValues", "Mesure", "Valeur moyenne des pages vues avant une transaction. Zéro dans 78 % des sessions (2 730 sessions > 0)."],
   ["SpecialDay", "Contexte", "Proximité d'un jour spécial (0 à 1). Non nul dans 1 251 sessions, uniquement en février et mai."],
   ["Month", "Temps", "Mois de la session : 10 mois présents (janvier et avril absents). Aucune année, aucun jour ni heure."],
   ["VisitorType", "Segment", "Returning_Visitor (10 551), New_Visitor (1 694), Other (85)."],
   ["TrafficType", "Segment", "20 codes numériques (1 à 20), anonymisés dans la fiche UCI. Libellés ajoutés via la table de correspondance fournie par l'étudiant (voir 2.4) : colonne dérivée TrafficSource."],
   ["Region, Browser, OperatingSystems", "Segment", "Codes numériques anonymisés, sans libellé géographique ni technique."],
   ["Weekend", "Segment", "Booléen : session un week-end (2 868) ou en semaine (9 462)."],
   ["Revenue", "Résultat", "Booléen : la session se termine par un achat (1 908 vrais). Il ne contient pas le montant."]],
  [4.3, 1.8, 10.3], size=9)
H("2.3 Bilan de disponibilité des données", 2)
T([["Information recherchée", "Variable disponible", "Disponibilité", "Conséquence pour l'analyse"],
   ["Sessions", "1 ligne = 1 session", "Oui", "Dénominateur des taux : sessions (et non utilisateurs, clics ou pages vues)."],
   ["Achats", "Revenue", "Oui", "Taux de conversion calculable."],
   ["Rebond au niveau session", "Nombre de pages (3 colonnes)", "Dérivable", "Session à page unique = somme des pages égale à 1. BounceRates n'est pas un indicateur de session."],
   ["Parcours / étapes d'entonnoir", "PageValues, pages, Revenue", "Partielle", "Pas d'événements panier ou paiement : entonnoir approximé par des proxys."],
   ["Évolution temporelle", "Month", "Partielle", "Granularité mensuelle, 10 mois, pas d'année : pas de tendance jour/semaine, pas de saisonnalité annuelle prouvable."],
   ["Sources de trafic", "TrafficType + table de correspondance", "Oui (libellés à valider)", "Sources nommées grâce à une documentation complémentaire dont le libellé est « proposé » : à citer et à confirmer ; absente de la fiche UCI consultée."],
   ["Type de visiteur", "VisitorType", "Oui", "Comparaison nouveau / récurrent possible."],
   ["Région", "Region", "Partielle", "Codes sans libellé ; conversion quasi uniforme (12,9 % à 16,8 %)."],
   ["Coût publicitaire, CPC, coût par conversion", "Absent", "Non", "CPC, CPA et ROAS non calculables : non inventés."],
   ["Impressions et clics, CTR", "Absent", "Non", "CTR non calculable."],
   ["Chiffre d'affaires, panier moyen", "Absent (Revenue booléen)", "Non", "Aucun KPI monétaire."],
   ["Identifiant session ou utilisateur, horodatage", "Absent", "Non", "Doublons non prouvables ; pas d'analyse de cohorte ni de fréquence."]],
  [3.7, 3.6, 2.0, 7.1], size=9)

# --------------------------------------------------------------------- 3. nettoyage
H("2.4 Origine des noms de sources de trafic", 2)
P("La fiche UCI ne fournit que des codes numériques. Une documentation complémentaire trouvée par l'étudiant associe chaque code à une source « proposée » (1 = Google Organic Search, 2 = Google Ads, 3 = Bing Organic Search, 4 = Bing Ads, 5 = Facebook, 6 = Instagram, 7 = YouTube, 8 = TikTok, 9 = Pinterest, 10 = Email Marketing, 11 = Direct Traffic, 12 = Referral Websites, 13 = Affiliate Marketing, 14 = Display Advertising, 15 = SMS Marketing, 16 = LinkedIn, 17 = X (Twitter), 18 = Snapchat, 19 = Shopping Comparison Sites, 20 = Other Campaigns). Cette table est stockée dans data/traffic_labels.csv et appliquée par le script de nettoyage.")
P("**Précaution :** le terme « proposée » indique une correspondance non officielle du jeu de données d'origine. Les analyses par source sont donc à présenter comme valables sous réserve de cette table, dont la référence exacte doit être citée dans les sources (section 10).", italic=False)
H("3. Préparation et nettoyage des données")
P("Le fichier original est conservé tel quel (data/online_shoppers_intention_ORIGINAL.csv). Le jeu nettoyé (data/online_shoppers_clean.csv) est produit par le script src/prepare_data.py, reproductible. Principe appliqué : **aucune observation n'est supprimée simplement parce qu'elle paraît inhabituelle** ; les cas douteux sont signalés par des drapeaux.")
T([["Problème détecté", "Méthode choisie et justification", "Impact"],
   ["Valeurs manquantes : 0", "Contrôle effectué (isna) ; aucun traitement nécessaire, aucune imputation.", "Aucun"],
   ["125 lignes identiques (76 motifs distincts)", "**Signalées (is_duplicate_flag), non supprimées.** Sans identifiant ni horodatage, deux lignes identiques ne prouvent pas une double saisie : 118 de ces 125 lignes sont des sessions à une page sans durée, naturellement identiques, et aucune ne contient d'achat. Les retirer biaiserait le rebond. Test de sensibilité ci-dessous.", f"Conversion {pc(K['conversion'],2)} → {pc(X['conv_dedup'],2)} et rebond {pc(K['bounce'],2)} → {pc(X['bounce_dedup'],2)} si elles étaient supprimées"],
   ["Libellé « June » incohérent avec les autres mois abrégés", "Harmonisé en « Jun » ; ajout de month_num pour l'ordre chronologique.", "Aucun sur les valeurs"],
   ["Types : Revenue et Weekend booléens ; codes catégoriels stockés en nombres", "Revenue converti en 0/1 (calcul de moyennes) ; Region, TrafficType, Browser, OperatingSystems traités comme des codes, jamais comme des quantités.", "Aucun"],
   ["6 sessions avec 0 page vue", "Conservées, signalées (flag_zero_pages) : sessions vides, non comptées comme rebond.", "6 lignes signalées"],
   ["175 sessions avec ExitRates < BounceRates", "Conservées, signalées (flag_exit_lt_bounce) : l'écart est théoriquement inattendu, cause inconnue (agrégation par page).", "175 lignes signalées"],
   ["Valeurs extrêmes : 413 sessions (pages produit) et 402 (durée produit) au-delà de Q3 + 3×IQR ; durée maximale 63 974 s (≈ 17,8 h)", "Conservées et signalées (outlier_*). Elles peuvent correspondre à des visiteurs réellement très engagés ou à des sessions laissées ouvertes. Les KPI retenus sont des proportions, donc insensibles à ces extrêmes ; on utilise des médianes pour les durées.", "Aucun sur les KPI"],
   ["Pages vues > 0 mais durée = 0 (717 sessions en produit)", "Conservé : normal en mesure d'audience, la dernière page d'une session n'a pas de durée mesurable.", "Aucun"],
   ["Variables manquantes pour l'analyse", "Création de variables dérivées : total_pages, total_duration_s, is_bounce, is_engaged, high_intent (PageValues > 0), high_intent_abandon, VisitorType_FR, TrafficSource (via data/traffic_labels.csv), weekend_label.", "+ 15 colonnes (dont drapeaux)"]],
  [4.2, 8.7, 3.5], size=9)
H("3.1 Résumé avant / après", 2)
T([["Indicateur", "Avant (original)", "Après (nettoyé)"],
   ["Lignes", "12 330", "12 330 (aucune suppression)"], ["Colonnes", "18", "33 (15 dérivées ou drapeaux)"], ["Valeurs manquantes", "0", "0"],
   ["Doublons", "125 non repérés", "125 signalés, conservés"], ["Libellé de mois", "« June »", "« Jun »"], ["Revenue", "Booléen", "Entier 0/1"],
   ["Incohérences", "Non repérées", "181 lignes signalées (6 + 175)"]], [5.5, 5.0, 5.9], size=9.5)
FIG(ROOT / "report" / "fig_distrib.png", "Figure 1 : distributions asymétriques (très forte concentration près de zéro, longue traîne).", 15)

# --------------------------------------------------------------------- 4. KPI
H("4. Méthodologie de sélection des KPI")
P("Rappel du cours : une métrique est une mesure chiffrée ; un KPI est une métrique choisie pour suivre un objectif important ; un indicateur s'interprète selon son dénominateur, son périmètre et sa période ; un KPI éclaire une décision mais ne prouve pas une cause. Cinq KPI ont été retenus (maximum autorisé : 5) à partir des données réellement disponibles.")
T([["Objectif", "Question", "KPI", "Formule", "Cible", "Période", "Décision attendue"],
   ["Augmenter les achats", "Quelle part des sessions convertit ?", "Taux de conversion", "Sessions avec achat ÷ sessions × 100", "Non définie (réf. interne 15,5 %)", "10 mois (févr.–déc.)", "Prioriser les chantiers conversion"],
   ["Réduire les pertes à l'entrée", "Les visiteurs partent-ils après une seule page ?", "Taux de rebond (session)", "Sessions à 1 page ÷ sessions × 100", "Non définie (réf. 4,8 %)", "Idem", "Revoir pages d'entrée et sources"],
   ["Réduire les pertes avant l'achat", "Combien de sessions à intention forte échouent ?", "Abandon à intention forte (proxy)", "Sessions PageValues > 0 sans achat ÷ sessions PageValues > 0 × 100", "Non définie (réf. 43,7 %)", "Idem", "Auditer le tunnel, relancer"],
   ["Faire progresser les sessions dans le parcours", "Quelle part des sessions atteint un signal d'intention forte ?", "Accès à l'intention forte (proxy)", "Sessions avec PageValues > 0 ÷ sessions × 100", "Non définie (réf. 22,1 %)", "Idem", "Agir sur les pages produit et la mise en avant"],
   ["Améliorer l'acquisition", "Les nouveaux visiteurs convertissent-ils ?", "Conversion des nouveaux visiteurs", "Achats des nouveaux ÷ sessions des nouveaux × 100", "Non définie (réf. 24,9 %)", "Idem", "Ajuster acquisition et onboarding"]],
  [2.2, 2.5, 2.2, 3.1, 2.1, 1.8, 2.5], size=8)
P("**À propos des cibles.** Le dataset ne fournit aucune cible et le cours n'en impose pas pour ce cas. Aucune cible n'a donc été inventée : le dashboard compare chaque KPI à la valeur globale du dataset (référence interne, non une cible) et permet à l'utilisateur de saisir ses propres cibles de manière optionnelle.")

def kpi_block(title, rows):
    H(title, 2); T([["Étape", "Contenu"]] + rows, [3.6, 12.8], size=9.5, first_col_bold=True)

kpi_block("KPI 1 : Taux de conversion", [
    ["Objectif", "Augmenter le nombre de sessions qui se terminent par un achat : c'est l'objectif central du site marchand et le résultat que tous les autres KPI cherchent à expliquer."],
    ["Question d'analyse", "Quelle proportion des sessions aboutit à un achat, et comment varie-t-elle selon le mois, la source ou le type de visiteur ?"],
    ["Métrique / KPI", "Taux de conversion des sessions. Retenu car il répond directement à la question, a un dénominateur clair (sessions) et ne dépend que de Revenue."],
    ["Formule", "Sessions avec Revenue = 1 ÷ nombre total de sessions × 100."],
    ["Données", "Revenue ; une ligne = une session."],
    ["Cible", "Non définie. Référence interne : valeur globale 15,5 %."],
    ["Période", "Les 10 mois du dataset (févr. à déc.) ; comparaison mensuelle possible."],
    ["Interprétation", "Un taux plus élevé signifie que davantage de sessions se concluent par un achat. Il ne dit pas pourquoi, et le dénominateur est une session, pas un utilisateur unique."],
    ["Décision", "Si le taux est bas dans un segment (mois, source), prioriser les tests d'amélioration sur ce segment."],
    ["Pourquoi pas d'autres ?", "CPA, ROAS et coût par conversion : coûts absents. Panier moyen et chiffre d'affaires : montants absents."]])
kpi_block("KPI 2 : Taux de rebond (session à page unique)", [
    ["Objectif", "Limiter les visiteurs perdus dès l'entrée, avant toute exploration."],
    ["Question d'analyse", "Quelle part des sessions se limite à une seule page ?"],
    ["Métrique / KPI", "Taux de rebond au niveau session. La colonne BounceRates n'est pas utilisée directement : c'est une moyenne par page mesurée par l'outil d'analytics, qui ne répond pas à « quelle part des sessions rebondit ». Le rebond est donc recalculé à partir du nombre de pages."],
    ["Formule", "Sessions où Administrative + Informational + ProductRelated = 1 ÷ sessions × 100."],
    ["Données", "Administrative, Informational, ProductRelated."],
    ["Cible", "Non définie. Référence interne : 4,8 %."],
    ["Période", "10 mois."],
    ["Interprétation", "Un rebond bas indique que presque toutes les sessions explorent au moins une seconde page. Les 6 sessions à 0 page sont exclues du numérateur."],
    ["Décision", "Si le rebond est élevé pour une source, examiner la cohérence entre promesse et page d'atterrissage."],
    ["Pourquoi pas d'autres ?", "Taux de sortie (ExitRates) : redondant avec le rebond et moins lisible au niveau session."]])
kpi_block("KPI 3 : Taux d'abandon à intention forte (proxy)", [
    ["Objectif", "Réduire les pertes avant l'achat chez les visiteurs qui montrent un signal d'intention."],
    ["Question d'analyse", "Parmi les sessions ayant atteint des pages liées à une transaction, combien n'achètent pas ?"],
    ["Métrique / KPI", "Taux d'abandon à intention forte. Le cours cite le taux d'abandon (panier) ; le dataset n'ayant pas d'événement panier, PageValues > 0 sert de proxy d'intention. Ce n'est pas un taux d'abandon de panier."],
    ["Formule", "Sessions avec PageValues > 0 et Revenue = 0 ÷ sessions avec PageValues > 0 × 100."],
    ["Données", "PageValues, Revenue."],
    ["Cible", "Non définie. Référence interne : 43,7 %."],
    ["Période", "10 mois."],
    ["Interprétation", "Environ 4 sessions à intention forte sur 10 n'aboutissent pas. Limite : PageValues intègre la valeur des transactions passées, donc les sessions avec achat ont mécaniquement une valeur ; la mesure est un signal, pas un état du tunnel. De plus, 370 achats ont PageValues = 0 et sont hors de ce périmètre."],
    ["Décision", "Auditer le tunnel (pages liées à la transaction), tester des relances et des parcours de paiement simplifiés."],
    ["Pourquoi pas d'autres ?", "Taux d'abandon de panier réel : événements panier absents (non calculable)."]])
kpi_block("KPI 4 : Accès à l'intention forte (proxy)", [
    ["Objectif", "Faire progresser les sessions de la simple navigation vers un signal d'intention d'achat, étape située avant l'abandon."],
    ["Question d'analyse", "Quelle part des sessions atteint des pages associées à une transaction ?"],
    ["Métrique / KPI", "Accès à l'intention forte. Il complète le KPI 3 : le KPI 4 mesure l'entrée dans cette étape, le KPI 3 la perte à l'intérieur de cette étape. Les deux ont des dénominateurs différents (sessions et sessions à intention forte) et ne sont pas redondants."],
    ["Formule", "Sessions avec PageValues > 0 ÷ sessions × 100."],
    ["Données", "PageValues."],
    ["Cible", "Non définie. Référence interne : 22,1 %."],
    ["Période", "10 mois."],
    ["Interprétation", "Environ 1 session sur 5 atteint ce signal. Limite : PageValues est calculé par l'outil de mesure à partir de pages liées aux transactions, donc c'est un proxy et non une étape observée de parcours."],
    ["Décision", "Si l'accès est faible dans un segment, travailler la mise en avant des produits et le chemin vers les pages liées à l'achat."],
    ["Pourquoi pas d'autres ?", "Taux d'ajout au panier : événement absent du dataset (non calculable)."]])
kpi_block("KPI 5 : Taux de conversion des nouveaux visiteurs", [
    ["Objectif", "Mesurer la qualité de l'acquisition : les nouveaux visiteurs achètent-ils ?"],
    ["Question d'analyse", "Les nouveaux visiteurs convertissent-ils autant que le reste du trafic ?"],
    ["Métrique / KPI", "Conversion restreinte au périmètre VisitorType = New_Visitor. Distinct du KPI 1 car il répond à une question d'acquisition et non de performance globale. Attention : les nouveaux visiteurs sont concentrés sur certaines sources (cf. section 6), l'écart avec les récurrents est donc en partie lié au mix de sources."],
    ["Formule", "Achats des nouveaux visiteurs ÷ sessions de nouveaux visiteurs × 100."],
    ["Données", "VisitorType, Revenue."],
    ["Cible", "Non définie. Référence interne : 24,9 %."],
    ["Période", "10 mois."],
    ["Interprétation", "À comparer à celle des visiteurs récurrents (13,9 %). Limite : sessions et non utilisateurs, et visiteur « nouveau » défini par l'outil de mesure."],
    ["Décision", "Si les nouveaux convertissent bien, soutenir l'acquisition ; sinon revoir les pages d'accueil et l'onboarding."],
    ["Pourquoi pas d'autres ?", "Taux de visiteurs récurrents : informatif mais ne mesure pas la performance."]])
P("**Indicateurs écartés** : CTR, CPC, coût par conversion, ROAS (données absentes) ; durée moyenne de session (très sensible aux valeurs extrêmes, redondante avec la conversion) ; taux de sortie (redondant avec le rebond).", after=4)

# --------------------------------------------------------------------- 5. calculs
H("5. Calculs et résultats")
T([["KPI", "Calcul", "Résultat", "Cible", "Lecture"],
   ["Taux de conversion", f"{fmt(K['purchases'])} ÷ {fmt(K['sessions'])} × 100", f"**{pc(K['conversion'])}**", "Non définie", "Environ 1 session sur 6.5 achète"],
   ["Taux de rebond", f"{fmt(X['bounce_n'])} ÷ {fmt(K['sessions'])} × 100", f"**{pc(K['bounce'])}**", "Non définie", "Très peu de sessions à page unique"],
   ["Abandon à intention forte", f"{fmt(X['hi_abandon_n'])} ÷ {fmt(K['hi_sessions'])} × 100", f"**{pc(K['hi_abandon'])}**", "Non définie", "Principal gisement de pertes"],
   ["Accès à l'intention forte", f"{fmt(K['hi_sessions'])} ÷ {fmt(K['sessions'])} × 100", f"**{pc(K['intent_access'])}**", "Non définie", "Environ 1 session sur 5"],
   ["Conversion nouveaux visiteurs", f"422 ÷ {fmt(K['new_sessions'])} × 100", f"**{pc(K['new_conversion'])}**", "Non définie", "Supérieure à la moyenne globale"]],
  [3.7, 4.0, 2.2, 2.2, 4.3], size=9)
H("5.1 Entonnoir de conversion", 2)
fn = R["funnel"]
T([["Étape", "Sessions", "% des sessions", "Perte vs étape précédente"]] +
  [[f["Étape"], fmt(f["Sessions"]), pc(f["Sessions"] / fn[0]["Sessions"] * 100, 0), "—" if i == 0 else fmt(fn[i - 1]["Sessions"] - f["Sessions"])] for i, f in enumerate(fn)],
  [6.2, 3.0, 3.2, 4.0], size=9.5)
P(f"L'entonnoir est une approximation : l'étape « intention forte » est un proxy et {X['purchases_no_pv']} achats ont un PageValues nul (ils sont hors de l'étape finale). La grande perte se situe entre l'engagement et l'intention forte (de {fmt(fn[1]['Sessions'])} à {fmt(fn[2]['Sessions'])} sessions), puis entre l'intention forte et l'achat ({fmt(fn[2]['Sessions'] - fn[3]['Sessions'])} sessions).", italic=False)
FIG(ROOT / "report" / "fig_entonnoir.png", "Figure 2 : entonnoir de conversion (proxy PageValues).", 14.5)
H("5.2 Comparaison par mois", 2)
mo = R["month"]
T([["Mois", "Sessions", "Achats", "Conversion"]] + [[m["Month"], fmt(m["sessions"]), fmt(m["achats"]), pc(m["conversion"])] for m in mo], [4, 4, 4, 4.4], size=9.5)
FIG(ROOT / "report" / "fig_mois.png", "Figure 3 : sessions (barres) et taux de conversion (ligne) par mois ; pointillé = moyenne globale.", 15)
H("5.3 Comparaison par type de visiteur", 2)
vs = {v["VisitorType_FR"]: v for v in R["visitor"]}
T([["Segment", "Sessions", "Achats", "Conversion"]] + [[n, fmt(vs[n]["sessions"]), fmt(vs[n]["achats"]), pc(vs[n]["conversion"])] for n in ("Nouveau visiteur", "Visiteur récurrent", "Autre")], [5, 3.6, 3.6, 4.2], size=9.5)
P("Le segment « Autre » (85 sessions) est trop petit pour être interprété.", italic=True, color=GREY)
H("5.4 Comparaison des sources de trafic (8 plus volumineuses)", 2)
tr = R["traffic"][:8]
T([["Source", "Sessions", "Achats", "Conversion", "Abandon int. forte", "Rebond"]] + [[t["TrafficSource"], fmt(t["sessions"]), fmt(t["achats"]), pc(t["conversion"]), pc(t["abandon"]), pc(t["bounce"])] for t in tr], [4.6, 2.4, 2.4, 2.4, 2.6, 2.0], size=9.5)
FIG(ROOT / "report" / "fig_sources.png", "Figure 4 : conversion par source de trafic ; pointillé = moyenne globale.", 15)
H("5.5 Engagement produit et abandon par type de visiteur", 2)
T([["Pages produit vues", "Sessions", "Achats", "Conversion"]] + [[e["Tranche"], fmt(e["sessions"]), fmt(e["achats"]), pc(e["conversion"])] for e in R["engagement"]], [5, 3.6, 3.6, 4.2], size=9.5)
va = R["visitor_abandon"]
P(f"Abandon à intention forte par type de visiteur : nouveaux {pc(va['Nouveau visiteur'])}, récurrents {pc(va['Visiteur récurrent'])} (segment « Autre » : {pc(va['Autre'])}, très peu de sessions). La conversion croît avec le nombre de pages produit vues ; cette relation est une corrélation et ne prouve pas que voir plus de pages provoque l'achat.")

# --------------------------------------------------------------------- 6. analyse
H("6. Analyse et interprétation")
P("Pour chaque résultat : **constat** (ce que montrent les données), **hypothèse** (ce qui pourrait l'expliquer) et **décision** (ce qui peut être testé). Aucune cause n'est démontrée.")
H("6.1 Principaux constats", 2)
T([["Constat (donnée)", "Hypothèse à vérifier", "Décision à tester"],
   [f"{pc(K['hi_abandon'])} des sessions à intention forte n'achètent pas ({fmt(X['hi_abandon_n'])} sessions). Taux d'abandon : 48,8 % chez les visiteurs récurrents contre 13,6 % chez les nouveaux.", "Les visiteurs récurrents comparent, reviennent plus tard ou rencontrent un frottement au paiement.", "Audit du tunnel ; relance des paniers ; test A/B de simplification du paiement pour les récurrents."],
   [f"Conversion des nouveaux visiteurs : {pc(K['new_conversion'])} contre 13,9 % pour les récurrents. L'écart persiste hors novembre (23,1 % contre 10,5 %).", "Les nouveaux arrivent avec un besoin précis ; les récurrents incluent des visites de veille.", "Ne pas réduire l'acquisition ; mesurer la fidélisation (offres, rappels)."],
   [f"La conversion varie fortement selon le mois : {pc(mo[-2]['conversion'])} en novembre contre 10,1 % en mars et 1,6 % en février (3 achats pour 184 sessions).", "Effet de saison ou de campagne ; février repose sur un échantillon trop petit.", "Planifier les efforts avant novembre ; vérifier février avec davantage de données."],
   ["Sources : TikTok 27,7 % (343 sessions), Google Ads 21,6 % (3 913) et Email Marketing 20,0 % (450) contre Affiliate Marketing 5,8 %, Bing Organic Search 8,8 % et Google Organic Search 10,7 %. Affiliate Marketing : 65,7 % d'abandon à intention forte.", "Qualité de trafic ou adéquation annonce / page de destination ; les petites sources (TikTok : 343 sessions) sont plus instables. Noms de sources sous réserve de la table de correspondance (2.4).", "Examiner les campagnes TikTok et Email (fort rendement) ; auditer l'affiliation ; confirmer les noms de sources."],
   [f"Rebond (session) : {pc(K['bounce'])}. Les sessions à page unique convertissent à {pc(X['conv_bounce'])}. Rebond plus élevé sur Google Organic Search (8,0 %) et Bing Organic Search (7,7 %).", "Peu de pertes à l'entrée : le problème se situe plus loin dans le parcours.", "Priorité plus faible que le tunnel ; surveiller le trafic organique."],
   [f"Sessions proches d'un jour spécial : {pc(X['conv_special'])} contre {pc(X['conv_nospecial'])} hors jour spécial ({fmt(X['n_special'])} sessions, uniquement févr. et mai).", "Effet confondu avec le mois (février et mai convertissent peu) : non attribuable au jour spécial.", "Ne pas conclure ; collecter plus de périodes."],
   ["Les nouveaux visiteurs sont très concentrés selon la source : 57 % du trafic Facebook et 51 % de TikTok, contre 1,5 % du trafic Google Organic Search. Si les visiteurs récurrents avaient le mix de sources des nouveaux, leur conversion serait de 18,8 % au lieu de 13,9 %.", "Une partie de l'écart nouveaux / récurrents (24,9 % contre 13,9 %) vient du mix de sources ; il reste un écart d'environ 6 points.", "Interpréter KPI 5 avec prudence ; comparer à l'intérieur d'une même source."],
   [f"Week-end : {pc(X['conv_weekend'])} contre {pc(X['conv_week'])} en semaine.", "Comportement de loisir plus propice à l'achat.", "Test d'horaires de campagnes ; écart modeste."]],
  [6.4, 5.0, 5.0], size=8.5)
H("6.2 Limites de l'analyse", 2)
for l in ["Dataset construit : une session par utilisateur sur un an, conversion non représentative d'un trafic réel (cf. section 2.1).",
          "Mois sans année, janvier et avril absents : pas de tendance continue ni de saisonnalité prouvée.",
          "Noms de sources issus d'une table « proposée » fournie par l'étudiant (non présente dans la fiche UCI) ; régions, navigateurs, systèmes restent anonymisés.",
          "Pas de coût ni de montant : aucun KPI financier (CPC, CPA, ROAS, panier moyen).",
          "Abandon à intention forte : proxy via PageValues, non un taux d'abandon de panier ; 370 achats hors périmètre ; PageValues intègre l'issue des transactions.",
          "Corrélation n'est pas causalité : les écarts entre segments peuvent être confondus (mois, source, type de visiteur).",
          "Doublons conservés : leur retrait ferait passer le rebond de 4,84 % à 3,92 % (sensibilité documentée)."]:
    B(l)

# --------------------------------------------------------------------- 7. dashboard
H("7. Présentation du dashboard ADEX")
P("**Objectif.** Permettre, en quelques secondes et pendant les 5 minutes de présentation, de répondre à des questions simples : quel objectif est suivi, quels KPI le mesurent, quels résultats, quelles cibles, où se situent les pertes. Les décisions envisagées sont portées par le rapport (section 8) et la présentation orale, pas par le dashboard.")
FIG(ROOT / "screenshots" / "dashboard_full.png", "Figure 5 : dashboard ADEX (vue sans filtre).", 13)
T([["Zone", "Contenu", "Justification"],
   ["En-tête", "Logo ADEX, titre, objectif, source, période", "Contexte immédiat ; logo discret."],
   ["Filtres", "Période (curseur de mois), type de visiteur (boutons multi-choix), source de trafic nommée (liste, vide = toutes), jour (semaine / week-end), cibles optionnelles, bouton Réinitialiser ; compteur de sessions sélectionnées", "Variables réellement disponibles ; aucun choix = aucun filtre (pas d'étiquettes à retirer) ; actualisent KPI et graphiques ; cibles saisies par l'utilisateur, jamais inventées."],
   ["Rangée 1 : volumes", "Sessions avec achat, à page unique, à intention forte, perdues à intention forte, de nouveaux visiteurs", "Numérateurs des KPI affichés avec leur dénominateur (« sur 12 330 sessions »), pour ne pas confondre sessions, utilisateurs et pages vues."],
   ["Rangée 2 : 5 KPI", "Conversion, rebond, accès à l'intention forte, abandon à intention forte, conversion des nouveaux visiteurs ; écart vs référence globale ou statut vs cible", "Chaque KPI est sous son numérateur ; la carte bleue est le KPI principal."],
   ["Graphique 1", "Entonnoir de conversion avec taux de passage entre étapes", "Localise les pertes dans le parcours ; proxy PageValues explicité en note."],
   ["Graphique 2", "Focus – Navigation produit : sessions avec au moins 1, 6, 16 et 41 pages produit, avec taux de passage et conversion de chaque étape", "Remplace une analyse des étapes de paiement (informations, livraison, paiement) absente du dataset ; montre que la conversion croît avec la profondeur de navigation (corrélation seulement)."],
   ["Graphique 3", "Évolution mensuelle : sessions, sessions à intention forte, achats", "Seule dimension temporelle disponible ; compare plusieurs indicateurs sur une même période."],
   ["Graphique 4", "Conversion par source de trafic nommée (8 plus grosses)", "Comparaison de sources du cours ; indique où agir sur l'acquisition."],
   ["Graphique 5", "Nouveaux vs récurrents : conversion et abandon à intention forte", "Montre l'écart d'abandon (48,8 % contre 13,6 %), cœur du problème identifié."]],
  [3.0, 6.4, 7.0], size=9)
P("**Lancement :** pip install -r requirements.txt puis streamlit run app.py (détails dans README.md). Le dashboard a été testé dans un navigateur réel : exécution sans erreur, filtres (période, visiteur, source, jour, réinitialisation), cas « aucun résultat » géré, et vérification croisée avec un calcul pandas indépendant (ex. sources TikTok + Facebook : 603 sessions, 151 achats, conversion 25,0 % ; avec en plus le filtre nouveaux visiteurs : 324 sessions, 89 achats, conversion 27,5 %).")
P("Le style visuel (cartes blanches arrondies, carte principale en dégradé bleu, fond gris clair, accent noir, bleu pour les données) s'inspire des designs de référence fournis (tableau de bord de vente et vue « Overview » de Google Analytics avec entonnoir et taux de passage), avec des couleurs compatibles avec le logo noir et blanc. Les éléments non calculables à partir des données (ajouts au panier, étapes de paiement, montants, appareils) n'ont pas été reproduits ; l'analyse des étapes de paiement est remplacée par une analyse de la profondeur de navigation produit.")

# --------------------------------------------------------------------- 8. reco
H("8. Recommandations et décisions")
T([["Action proposée", "Résultat qui la justifie", "KPI de suivi"],
   ["1. Auditer le tunnel de paiement et tester une relance des sessions à intention forte, en priorité pour les visiteurs récurrents", f"{pc(K['hi_abandon'])} d'abandon à intention forte ; 48,8 % chez les récurrents", "Abandon à intention forte ; conversion"],
   ["2. Examiner les campagnes TikTok, Google Ads et Email (forte conversion), auditer Affiliate Marketing, Bing Organic et Google Organic (faible conversion), et corriger les pages de destination", "Écart de 5,8 % à 27,7 % entre sources", "Conversion par source ; rebond par source"],
   ["3. Préparer la période de forte conversion (novembre) et vérifier février avec plus de données", "25,4 % en novembre ; échantillon de février très faible", "Conversion mensuelle"],
   ["4. Maintenir l'acquisition de nouveaux visiteurs et mesurer la fidélisation", "24,9 % contre 13,9 %", "Conversion nouveaux visiteurs"]],
  [7.2, 5.4, 3.8], size=9)
P("**Informations supplémentaires nécessaires :** confirmation de la table de correspondance des sources, coûts publicitaires (CPA, ROAS), montants des commandes, événements panier et paiement, identifiants de session ou d'utilisateur, dates complètes. Les cibles devront être fixées par l'entreprise à partir de son historique.")

# --------------------------------------------------------------------- 9. conclusion
H("9. Conclusion")
P(f"**Réponse à la problématique.** Les pertes se concentrent moins à l'entrée (rebond de {pc(K['bounce'])}) qu'en cours de parcours : {pc(K['hi_abandon'])} des sessions à intention forte n'aboutissent pas, surtout chez les visiteurs récurrents. Les nouveaux visiteurs et certaines sources convertissent nettement mieux que la moyenne de {pc(K['conversion'])}.")
P("**Valeur ajoutée des KPI.** Chaque indicateur répond à une question précise, avec formule, dénominateur et périmètre explicites ; la comparaison par segment transforme une moyenne unique en pistes d'action ciblées.")
P("**Limites du mini-cas.** Échantillon construit, absence de coûts, de montants et de dates complètes, sources anonymisées, proxy pour l'intention. Les résultats guident des tests et ne prouvent aucune cause.")

# --------------------------------------------------------------------- 10. sources
H("10. Sources")
for s in ["Sakar, C. & Kastro, Y. (2018). Online Shoppers Purchasing Intention Dataset. UCI Machine Learning Repository. https://doi.org/10.24432/C5F88Q (licence CC BY 4.0) : description du dataset, des variables et du protocole de construction.",
          "Sakar, C. O., Polat, S. O., Katircioglu, M., Kastro, Y. (2019). Real-time prediction of online shoppers' purchasing intention using multilayer perceptron and LSTM recurrent neural networks. Neural Computing and Applications.",
          "UCI Machine Learning Repository, fiche du dataset : https://archive.ics.uci.edu/dataset/468 : définitions de BounceRates, ExitRates, PageValues, SpecialDay.",
          "Cours 1 du module Analyse des données Web : définitions de métrique, KPI, cible, et démarche Objectif → Question → KPI → Formule → Cible → Période → Interprétation → Décision.",
          "Table de correspondance des codes de sources de trafic : documentation complémentaire du dataset fournie par l'étudiant (référence exacte à compléter avant remise).",
          "Outils : Python, pandas, Plotly, Streamlit."]:
    B(s)

H("Annexe : réponses rapides aux questions du professeur", 1)
T([["Question probable", "Réponse courte"],
   ["Pourquoi 5 KPI et pas le CTR ou le CPC ?", "Le dataset ne contient ni clics, ni impressions, ni coûts : ils ne sont pas calculables et n'ont pas été inventés."],
   ["Pourquoi pas de cible ?", "Aucune cible fournie ; une cible arbitraire n'aurait pas de justification. Le dashboard compare à la référence globale et accepte des cibles saisies."],
   ["Pourquoi recalculer le rebond ?", "BounceRates est une moyenne par page mesurée par l'outil ; le rebond de session est le nombre de sessions à page unique ÷ sessions."],
   ["L'abandon est-il un vrai abandon de panier ?", "Non : proxy via PageValues > 0, car aucun événement panier n'existe."],
   ["D'où viennent les noms des sources ?", "D'une documentation complémentaire qui « propose » une correspondance code → source ; absente de la fiche UCI. Les résultats par source sont donc sous réserve de cette table."],
   ["Les nouveaux visiteurs convertissent-ils mieux par nature ?", "Pas démontré : ils sont concentrés sur certaines sources ; à source égale, l'écart persiste mais se réduit."],
   ["Pourquoi garder les doublons ?", "Aucun identifiant ne permet de les prouver ; sensibilité documentée."],
   ["Peut-on dire que novembre cause la conversion ?", "Non : constat statistique uniquement, hypothèse de saisonnalité à vérifier."]],
  [6.0, 10.4], size=9.5)

# pied de page
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("ADEX Data · Mini-cas KPI · Page "); r.font.size = Pt(9); r.font.color.rgb = GREY; page_number(fp)
doc.save(ROOT / "report" / "ADEX_Rapport_KPI.docx"); print("docx ok")
