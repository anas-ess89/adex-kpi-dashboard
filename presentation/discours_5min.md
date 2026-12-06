# Discours oral : 5 minutes (≈ 530 mots + démonstration du dashboard, rythme calme)

## Diapositive 1 : Scénario et objectif (≈ 60 s)
Bonjour. Notre mini-cas porte sur les KPI et sur le choix des indicateurs selon l'objectif. Plutôt que d'imposer des KPI connus, nous sommes partis d'un dataset réel : « Online Shoppers Purchasing Intention », 12 330 sessions d'une boutique en ligne sur dix mois.
Le scénario est directement déduit des données : un responsable e-commerce ne dispose que de données de comportement de session. Il n'a ni coût publicitaire ni montant de commande. Son problème : seulement 15,5 % des sessions se terminent par un achat. Notre objectif est donc d'améliorer cette conversion, et de savoir où agir en premier.

## Diapositive 2 : Méthodologie et choix des KPI (≈ 75 s)
Pour chaque KPI, nous appliquons la démarche du cours 1 : objectif, question d'analyse, KPI, formule, cible, période, interprétation, décision.
Nous avons retenu cinq KPI. Le taux de conversion répond à « quelle part des sessions achète ? ». Le taux de rebond, recalculé comme les sessions à une seule page, mesure les pertes à l'entrée. L'abandon à intention forte mesure les pertes juste avant l'achat ; c'est un proxy fondé sur PageValues, car le dataset ne contient pas d'événement panier. L'accès à l'intention forte mesure la part des sessions qui atteignent ce signal. Enfin, la conversion des nouveaux visiteurs évalue l'acquisition.
Nous n'avons pas retenu le CTR, le CPC ni le coût par conversion : il n'y a ni clics, ni impressions, ni coûts. Et nous n'avons inventé aucune cible : elles sont saisissables dans le dashboard.

## Diapositive 3 : Dashboard ADEX et résultats (≈ 90 s)
Voici le dashboard ADEX. En haut, les filtres : mois, type de visiteur, source de trafic, semaine ou week-end. Puis les cinq cartes KPI : conversion 15,5 %, rebond 4,8 %, abandon à intention forte 43,7 %, accès à l'intention forte 22,1 % et conversion des nouveaux visiteurs 24,9 %. Chaque carte affiche la cible si elle est définie, sinon l'écart à la référence globale.
Dans le style d'un tableau de bord d'analytics, la première rangée donne les volumes, la seconde les KPI. Trois graphiques en blocs : l'entonnoir avec ses taux de passage, un focus sur la navigation produit, et l'évolution mensuelle des sessions, de l'intention forte et des achats. En bas, la conversion par source nommée et la comparaison nouveaux et récurrents. L'entonnoir montre que, sur 12 330 sessions, 2 728 montrent une intention forte et 1 536 achètent. [Démonstration : choisir TikTok et Facebook dans les sources, puis le bouton Nouveau visiteur ; tous les chiffres se mettent à jour.]

## Diapositive 4 : Interprétation et décisions (≈ 75 s)
Que disent les données ? Premier constat : les pertes se situent moins à l'entrée, avec 4,8 % de rebond, que dans le parcours : 1 192 sessions à intention forte n'achètent pas. Cet abandon atteint 48,8 % chez les visiteurs récurrents contre 13,6 % chez les nouveaux. Deuxième constat : la conversion varie de 5,8 % pour l'affiliation à 27,7 % pour TikTok, et de 10 % en mars à 25 % en novembre.
Nos hypothèses : un frottement au paiement ou des comparaisons chez les récurrents, une qualité de trafic différente selon les sources, et un effet de mix : les nouveaux visiteurs sont concentrés sur certaines sources. Les décisions à tester : auditer le tunnel de paiement, relancer les sessions à intention forte et examiner les campagnes TikTok et Email, et auditer l'affiliation.
En conclusion : un KPI éclaire une décision, mais ne prouve pas une cause. Les limites sont claires : échantillon construit, noms de sources issus d'une table complémentaire, pas de coûts. Merci de votre attention ; le rapport détaille chaque choix.
