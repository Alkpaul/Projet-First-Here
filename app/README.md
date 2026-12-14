# Interface opérateur à développer

L'interface réunira les observations de `outputs/simulation.jsonl` et
`outputs/webcam.jsonl`, identifiées par leur `id`. Elle affichera la source,
l'heure, le drone ou la caméra, le secteur et la position locale disponibles.
Pour la webcam, elle chargera le JPEG local d'origine et dessinera la boîte
sur une vue d'affichage sans modifier le fichier source.

Chaque signalement commencera à `a_verifier`. L'opérateur pourra le confirmer
(`confirme`) ou l'écarter (`ecarte`). La persistance des décisions sera séparée
des journaux bruts ; son stockage reste à développer.

La couverture de mission viendra de `outputs/visits.jsonl`, y compris l'alerte
de visibilité insuffisante en B4. Une visite ne prouve pas l'absence de personne.
La rangée D sera affichée hors zone. La vue opérateur ne recevra jamais le bloc
`ground_truth` du scénario ni le statut du leurre.

Le [contrat commun](../docs/observations.md) fait référence pour les deux binômes.
Aucune interface n'est implémentée dans ce dépôt de départ.
