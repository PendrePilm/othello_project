# Othello — TP Fondements de l'IA (version corrigée)

Projet Python pour jouer à Othello et comparer **Min-Max**, **Alpha-Bêta**, **NegaMax**, la table de transposition, l'ordonnancement des coups et quatre heuristiques : `absolu`, `positionnel`, `mobilite`, `mixte`.

**Origine** : [PendrePilm/othello_project](https://github.com/PendrePilm/othello_project), dossier `Bureau/othello_project/`. Cette livraison est une **version de travail reconstruite et corrigée à partir du code consulté**. Elle n'a pas été poussée vers GitHub. Les fichiers sont regroupés à la racine pour supprimer les doublons.

## Prérequis

Python 3.10+ pour les algorithmes et les benchmarks. Pygame est nécessaire uniquement pour l'interface :

```bash
python -m pip install -r requirements.txt
```

## Interface : jouer et enregistrer

```bash
python main.py
python main.py --humain noir --strategie-blanc positionnel --profondeur 2 --temps 1
python main.py --mode ia-ia --strategie-blanc mobilite --strategie-noir mixte --pause-ms 700 --journal partie.txt
python main.py --mode humain-ia --journal partie_humain.txt
python rejouer.py partie_humain.txt
```

La fenêtre Pygame reste réactive pendant le calcul de l'IA (recherche exécutée dans un thread). `--pause-ms` ralentit les parties IA–IA pour pouvoir les suivre. Le journal TXT contient les coups en notation A1–H8, les scores heuristiques et les statistiques IA. `rejouer.py` vérifie et reconstitue la partie en console.

## Tester

```bash
python -m unittest discover -s tests -v
python -O -m unittest discover -s tests -q
```

**Exécution effectuée** : 17 tests sur 17 réussis dans les deux modes. La partie graphique n'a **pas** été testée dans l'environnement de génération (Pygame n'y était pas installé).

## Comparer les algorithmes

```bash
python experiences_positions.py --positions 12 --profondeur 2 --graine 42 --sortie resultats/algorithmes_p2_12positions.csv
```

Le script teste six configurations sur les mêmes positions, sans timeout : Min-Max pur, Alpha-Bêta pur, NegaMax pur, Alpha-Bêta avec cache seul, ordre seul et les deux. Il vérifie l'égalité des scores. Une profondeur `2` du TP représente **4 demi-coups**. Les nœuds incluent le coût de toutes les itérations de l'approfondissement itératif.

## Tournois de stratégies et ablations

```bash
python benchmark.py --scenario strategies --parties 20 --profondeur 1 --sans-timeout --graine 42 --sortie resultats/strategies_p1_20parties.csv
python benchmark.py --scenario optimisations --parties 4 --profondeur 2 --temps 0.5
python benchmark.py --scenario algorithmes --parties 4 --profondeur 1 --sans-timeout
python benchmark.py --help
```

Les ouvertures proviennent d'une graine fixe et chaque paire de parties échange les couleurs, avec la même ouverture. Pour les **comparaisons du nombre de nœuds**, désactiver les timeouts et vérifier que les profondeurs sont identiques ; pour la **force de jeu sous budget réel**, conserver un même temps limite et interpréter les profondeurs atteintes. Une graine fixe ne rend pas les résultats à timeout parfaitement reproductibles, car le temps dépend du matériel et de la charge machine.

## Rapport et graphiques

- `rapport/Rapport_TP_Othello.docx` : rapport **modifiable** (9 pages).
- `rapport/Rapport_TP_Othello_complet.pdf` : rapport **avec le code intégral en annexe** (25 pages).
- `rapport/Annexe_code_source.pdf` : code intégral en pièce jointe indépendante.
- `resultats/*.csv` : données mesurées à profondeur fixe.
- `rapport/figures/*.png` : figures construites depuis les CSV.
- `generer_figures.py` : regeneration des figures (`pip install pandas matplotlib`).
- `rapport/generer_rapport.py` et `rapport/generer_annexe.py` : scripts de production du rapport (`pip install python-docx reportlab pypdf`).

**À compléter avant remise** : identité / formation / enseignant sur la page de garde et **résultats de véritables parties humain contre IA** (Tableau 4). Le sujet n'impose pas nécessairement une expérience humain–IA quantitative, mais elle améliore la discussion. Ne pas présenter des matchs IA–IA comme des tests humains.

## Choix techniques et limites

- Le joueur **blanc** commence conformément à l'énoncé.
- Les stratégies sont : absolue (nombre de pions), positionnelle (poids fixes), mobilité (mobilité relative et coins), mixte (positionnelle 25 coups, mobilité au milieu, absolue quand ≤16 cases libres).
- Les coefficients mobilité/coins (10/35), la matrice et les seuils de phases sont explicités dans le rapport ; ce sont des choix empiriques non appris.
- La recherche à horizon fixe s'arrête à une feuille avant de générer ses coups ; l'évaluation continue de vérifier la terminalité, nécessaire pour privilégier les victoires certaines.
- Chaque IA possède son propre cache, conservé entre ses tours. Aucun cache n'est partagé entre joueurs.
- Les `assert` ne sont jamais utilisés pour exécuter un coup : les coups sont réellement joués même sous `python -O`.
- Le rapport discute les limites statistiques (seulement dix ouvertures distinctes par confrontation) et les limites des mesures de temps.

## Fichiers

| Fichier | Rôle |
|---|---|
| `game.py` | Règles et plateau |
| `ai.py` | Évaluations et trois algorithmes de recherche |
| `benchmark.py` | Tournois et export CSV |
| `experiences_positions.py` | Ablations contrôlées sur des positions identiques |
| `main.py` | Interface humaine et IA–IA réactive |
| `rejouer.py` | Relecture des coups journalisés |
| `tests/test_othello.py` | 17 tests automatisés |
| `generer_figures.py` | Générateur des graphiques scientifiques |
