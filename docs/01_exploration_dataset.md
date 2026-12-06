# Exploration du dataset (résumé)

- 12 330 lignes (1 ligne = 1 session) × 18 colonnes ; 0 valeur manquante ; 125 lignes identiques (118 sont des sessions à 1 page sans durée, 0 avec achat).
- Cible : `Revenue` (booléen) : 1 908 achats = 15,47 % des sessions.
- Mois présents : févr., mars, mai, juin, juil., août, sept., oct., nov., déc. (janv. et avr. absents ; pas d'année).
- Segments : VisitorType (récurrent 10 551, nouveau 1 694, autre 85), TrafficType (20 codes anonymisés), Region (9 codes), Weekend.
- Anomalies signalées et conservées : 6 sessions à 0 page ; 175 sessions avec ExitRates < BounceRates ; 413 et 402 valeurs extrêmes (pages produit, durée produit).
- Absents : coûts, clics, impressions, montants, identifiants, dates complètes, événements panier. Donc CTR, CPC, CPA, ROAS, panier moyen non calculables.
- Détail complet : rapport, sections 2 et 3.
