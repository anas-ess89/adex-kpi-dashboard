# ADEX Data : Mini-cas KPI (Analyse des données Web)

Dashboard interactif Streamlit + rapport + présentation, sur le dataset UCI *Online Shoppers Purchasing Intention* (12 330 sessions).

## Lancer le dashboard
```bash
pip install -r requirements.txt
streamlit run app.py
```
Ouvrir https://adex-data-anas.streamlit.app/. Python 3.10+ recommandé.

## Contenu
| Fichier / dossier | Rôle |
|---|---|
| `app.py` | Dashboard Streamlit (5 KPI en 2 rangées, 5 graphiques, filtres compacts, cibles optionnelles) |
| `src/prepare_data.py` | Nettoyage : original conservé, jeu nettoyé produit |
| `src/kpi.py` | Calcul des KPI (source unique : dashboard et rapport) |
| `src/build_report.py`, `src/make_report_assets.py` | Génération du rapport Word et de ses graphiques |
| `data/online_shoppers_intention_ORIGINAL.csv` | Dataset original (non modifié) |
| `data/traffic_labels.csv` | Table de correspondance code → source de trafic (documentation fournie par l'étudiant ; à citer) |
| `data/online_shoppers_clean.csv` | Dataset nettoyé (33 colonnes, 12 330 lignes) |
| `docs/` | Résumé de l'exploration, sélection des KPI, journal de nettoyage, résultats (JSON) |
| `report/` | Rapport complet : PDF et DOCX modifiable |
| `presentation/` | 4 diapositives (PPTX) et discours de 5 minutes |
| `screenshots/` | Capture du dashboard |

## Regénérer les données
```bash
python src/prepare_data.py   # produit data/online_shoppers_clean.csv
python src/kpi.py            # produit docs/kpi_results.json
```

## Choix à connaître
- Aucune cible n'est fournie : aucune n'est inventée. Les cartes comparent à la valeur globale (référence interne) ; des cibles peuvent être saisies via le bouton « Cibles ».
- « Abandon à intention forte » est un proxy basé sur `PageValues > 0` (pas d'événement panier dans le dataset).
- Les 125 lignes en double sont signalées, non supprimées (pas d'identifiant de session) ; la sensibilité est documentée dans le rapport.
