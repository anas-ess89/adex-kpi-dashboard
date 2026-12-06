const pptxgen = require("pptxgenjs");
const path = require("path");
const ROOT = path.resolve(__dirname, "..");
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; pres.title = "ADEX Data - Mini-cas KPI"; pres.author = "ADEX Data";
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
const BG = "EEF0F4", INK = "0F1115", BLUE = "2F6BFF", BL = "DCE7FF", GREY = "5A6074", W = "FFFFFF";
const logo = path.join(ROOT, "assets", "logo_adex.png"), shot = path.join(ROOT, "screenshots", "dashboard_full.png");
const card = (s, x, y, w, h, fill = W) => s.addShape(pres.ShapeType.roundRect, { x, y, w, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.12 });
const head = (s, title, n) => {
  s.background = { color: BG };
  s.addImage({ path: logo, x: 0.4, y: 0.25, w: 1.25, h: 0.458, altText: "Logo ADEX Data" });
  s.addText(title, { x: 1.85, y: 0.25, w: 7.2, h: 0.46, fontSize: 22, bold: true, color: INK, margin: 0, isTextBox: true });
  s.addText(`${n} / 4`, { x: 8.9, y: 0.3, w: 0.7, h: 0.35, fontSize: 11, color: GREY, align: "right", margin: 0, isTextBox: true });
};
const T = (s, text, o) => s.addText(text, Object.assign({ margin: 0, isTextBox: true, color: INK, fontFace: "Calibri", valign: "top" }, o));

// ---------------- Slide 1
let s = pres.addSlide(); head(s, "Scénario et objectif", 1);
const c1 = [["Contexte", "Boutique e-commerce. Le responsable suit uniquement des données de comportement de session (pas de coûts ni de montants)."],
            ["Dataset", "UCI « Online Shoppers Purchasing Intention » : 12 330 sessions, 18 variables, 10 mois, 1 908 achats."],
            ["Problématique", "Seules 15,5 % des sessions se terminent par un achat : où sont les pertes et que tester en priorité ?"]];
c1.forEach((c, i) => { const x = 0.4 + i * 3.1; card(s, x, 1.1, 2.9, 2.5);
  T(s, c[0], { x: x + 0.2, y: 1.25, w: 2.5, h: 0.35, fontSize: 15, bold: true, color: BLUE });
  T(s, c[1], { x: x + 0.2, y: 1.7, w: 2.5, h: 1.8, fontSize: 13, color: INK }); });
card(s, 0.4, 3.85, 9.2, 1.35, BLUE);
T(s, "OBJECTIF", { x: 0.65, y: 4.0, w: 3, h: 0.3, fontSize: 11, bold: true, color: "DCE7FF" });
T(s, "Améliorer la conversion des sessions en achats, en s'appuyant sur 5 KPI choisis à partir des données réellement disponibles.", { x: 0.65, y: 4.3, w: 8.7, h: 0.8, fontSize: 18, bold: true, color: W });
s.addNotes("Voir discours_5min.md : diapositive 1 (environ 60 s).");

// ---------------- Slide 2
s = pres.addSlide(); head(s, "Méthodologie et choix des KPI", 2);
card(s, 0.4, 1.0, 9.2, 0.6, "0F1115");
T(s, "Objectif → Question → KPI → Formule → Cible → Période → Interprétation → Décision", { x: 0.6, y: 1.0, w: 8.8, h: 0.6, fontSize: 14, bold: true, color: W, valign: "middle", align: "center" });
const k = [["Taux de conversion", "Quelle part des sessions achète ?", "achats ÷ sessions", "15,5 %"],
           ["Taux de rebond", "Part des sessions à une seule page ?", "sessions à 1 page ÷ sessions", "4,8 %"],
           ["Abandon à intention forte", "Sessions à signal d'achat qui échouent ?", "PageValues > 0 sans achat ÷ PageValues > 0", "43,7 %"],
           ["Accès à l'intention forte", "Quelle part atteint ce signal ?", "PageValues > 0 ÷ sessions", "22,1 %"],
           ["Conversion nouveaux visiteurs", "L'acquisition convertit-elle ?", "achats nouveaux ÷ sessions nouveaux", "24,9 %"]];
k.forEach((c, i) => { const w = 2.95, x = 0.4 + (i % 3) * 3.125, y = 1.8 + Math.floor(i / 3) * 1.55; card(s, x, y, w, 1.4);
  T(s, c[0], { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: 0.3, fontSize: 12.5, bold: true, color: BLUE });
  T(s, c[3], { x: x + 0.15, y: y + 0.42, w: 1.6, h: 0.5, fontSize: 24, bold: true, color: INK });
  T(s, c[1], { x: x + 0.15, y: y + 0.92, w: w - 0.3, h: 0.22, fontSize: 10.5, color: INK });
  T(s, c[2], { x: x + 0.15, y: y + 1.13, w: w - 0.3, h: 0.22, fontSize: 9, color: GREY, italic: true }); });
card(s, 6.525, 3.35, 2.95, 1.4, "0F1115");
T(s, "Non retenus", { x: 6.675, y: 3.45, w: 2.6, h: 0.3, fontSize: 12.5, bold: true, color: "9DBBFF" });
T(s, "CTR, CPC, coût par conversion : ni clics ni coûts dans le dataset. Aucune cible inventée.", { x: 6.675, y: 3.8, w: 2.65, h: 0.9, fontSize: 11, color: "FFFFFF" });

s.addNotes("Voir discours_5min.md : diapositive 2 (environ 75 s).");

// ---------------- Slide 3
s = pres.addSlide(); head(s, "Dashboard ADEX et résultats", 3);
const ih = 3.95, iw = ih * 1907 / 1963;  // ratio de la capture
card(s, 0.4, 1.0, iw + 0.2, ih + 0.2);
s.addImage({ path: shot, x: 0.5, y: 1.1, w: iw, h: ih, altText: "Capture du dashboard ADEX" });
const rx = 0.4 + iw + 0.45, rw = 9.6 - rx;
const kp = [["Conversion", "15,5 %", "réf. globale"], ["Rebond", "4,8 %", "réf. globale"], ["Abandon intention forte", "43,7 %", "réf. globale"], ["Accès intention forte", "22,1 %", "réf. globale"], ["Conversion nouveaux", "24,9 %", "vs 13,9 % récurrents"]];
kp.forEach((c, i) => { const y = 1.0 + i * 0.85; card(s, rx, y, rw, 0.78, i === 0 ? BLUE : W);
  T(s, c[0], { x: rx + 0.15, y: y + 0.07, w: rw - 0.3, h: 0.25, fontSize: 10.5, color: i === 0 ? BL : GREY });
  T(s, c[1], { x: rx + 0.15, y: y + 0.32, w: 1.3, h: 0.42, fontSize: 21, bold: true, color: i === 0 ? W : INK });
  T(s, c[2], { x: rx + 1.35, y: y + 0.45, w: rw - 1.45, h: 0.28, fontSize: 9, color: i === 0 ? BL : GREY }); });
T(s, "Cibles : non définies (aucune fournie). Comparaison à la référence interne ; cibles saisissables dans le dashboard.", { x: 0.4, y: 5.27, w: 9.2, h: 0.28, fontSize: 10, color: GREY, italic: true });
s.addNotes("Voir discours_5min.md : diapositive 3 (environ 90 s). Faire la démonstration des filtres en direct.");

// ---------------- Slide 4
s = pres.addSlide(); head(s, "Interprétation et décisions", 4);
card(s, 0.4, 1.0, 4.5, 2.35);
T(s, "Constats", { x: 0.6, y: 1.12, w: 4, h: 0.3, fontSize: 15, bold: true, color: BLUE });
T(s, [{ text: "Novembre : 25,4 % de conversion, mars : 10,1 %", options: { bullet: true, breakLine: true } },
      { text: "TikTok, Google Ads, Email : 20 à 28 % ; Affiliation, Bing et Google organique : 6 à 11 %", options: { bullet: true, breakLine: true } },
      { text: "Nouveaux : 24,9 % contre 13,9 % (écart en partie lié au mix de sources)", options: { bullet: true } }],
  { x: 0.6, y: 1.5, w: 4.1, h: 1.8, fontSize: 12.5, paraSpaceAfter: 6 });
card(s, 5.1, 1.0, 4.5, 2.35, INK);
T(s, "POINT D'ATTENTION", { x: 5.3, y: 1.12, w: 4, h: 0.3, fontSize: 11, bold: true, color: "9DBBFF" });
T(s, "1 192 sessions perdues", { x: 5.3, y: 1.45, w: 4.1, h: 0.5, fontSize: 24, bold: true, color: W });
T(s, "43,7 % des sessions à intention forte n'achètent pas : 48,8 % chez les récurrents, 13,6 % chez les nouveaux.", { x: 5.3, y: 2.1, w: 4.1, h: 1.1, fontSize: 12.5, color: "CBD2E3" });
card(s, 0.4, 3.55, 9.2, 1.7);
T(s, "Décisions à tester", { x: 0.6, y: 3.65, w: 4, h: 0.3, fontSize: 15, bold: true, color: BLUE });
T(s, [{ text: "Auditer le tunnel de paiement et relancer les sessions à intention forte (récurrents d'abord)", options: { bullet: true, breakLine: true } },
      { text: "Examiner TikTok et Email (fort rendement), auditer l'affiliation et le trafic organique", options: { bullet: true, breakLine: true } },
      { text: "Suivre : abandon à intention forte, conversion par source et par mois", options: { bullet: true } }],
  { x: 0.6, y: 4.0, w: 8.8, h: 0.9, fontSize: 12.5, paraSpaceAfter: 4 });
T(s, "Un KPI éclaire une décision mais ne prouve pas une cause : ce sont des hypothèses à valider par test.", { x: 0.6, y: 4.88, w: 8.8, h: 0.3, fontSize: 11, italic: true, color: GREY });
s.addNotes("Voir discours_5min.md : diapositive 4 (environ 75 s).");
pres.writeFile({ fileName: path.join(__dirname, "ADEX_Presentation_4_diapositives.pptx") }).then(() => console.log("ok"));
