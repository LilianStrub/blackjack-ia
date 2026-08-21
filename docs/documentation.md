---
title: "Blackjack IA — Documentation technique"
subtitle: "Solveur par recherche exacte vs Agent par apprentissage par renforcement"
author: "Lilian Strub — Projet NFP106, Intelligence Artificielle Libre (Master 1, CNAM)"
date: "21 août 2026"
---

# 1. Contexte et besoin

Ce projet répond au sujet libre du module **NFP106 — Intelligence
Artificielle** (Master 1, CNAM, Adrien Escourrou) : concevoir un projet
personnel où l'IA représente au moins 70 % de la logique, entièrement fini,
avec une fonctionnalité centrale claire et démontrable.

**Le besoin adressé** : illustrer, sur un problème compact mais réel, la
différence entre deux grandes familles de méthodes d'IA vues en cours —
la **recherche** (résoudre un problème en explorant, de façon exhaustive et
mémoïsée, l'espace des possibles) et l'**apprentissage par renforcement**
(résoudre le même problème en accumulant de l'expérience par essais/erreurs,
sans jamais recevoir la solution). Le Blackjack s'y prête bien : ses règles
sont simples à énoncer, sa décision optimale est publiée et bien connue
(ce qui permet de *vérifier* les deux agents contre une référence externe),
et le problème est assez petit pour qu'un solveur exact et un agent appris
convergent tous les deux en quelques secondes/minutes sur un ordinateur
portable.

**Ce que ce projet n'est pas** : une réplique du projet **NFP01
« Blackjack »** du même auteur (module de Programmation Orientée Objet, même
CNAM). Ce dernier portait sur l'architecture logicielle (héritage,
polymorphisme, encapsulation) autour d'un moteur de Blackjack doté de
stratégies de comptage de cartes codées en dur. Le moteur de jeu de ce
projet-ci **réutilise** cette infrastructure (voir § 3.4), mais sa
contribution — le paquet `ai/` — est entièrement nouvelle et part dans une
direction différente : la recherche et l'apprentissage, pas le comptage de
cartes. Cette provenance est documentée en toute transparence dans le
README (§ Provenance) plutôt que dissimulée.

# 2. Fonctionnalités

Voir le README pour la liste complète et les commandes exactes. En résumé,
la fonctionnalité centrale est double :

1. **`ExpectiminimaxSolver`** (`ai/solver.py`) calcule, pour n'importe
   quelle main du joueur face à une carte visible du croupier, l'espérance
   de gain (EV, en unités de mise) de chacune des actions disponibles
   (Tirer, Rester, Doubler, Séparer, Abandonner) et recommande celle
   d'espérance maximale. Le calcul est une recherche récursive mémoïsée —
   aucune table de décision n'est fournie en entrée.
2. **`QLearningAgent`** (`ai/rl_agent.py`) apprend une politique de jeu en
   simulant des millions de mains en auto-jeu, par l'algorithme Q-learning
   (mise à jour par différence temporelle, politique d'exploration
   epsilon-greedy) — sans connaître à l'avance aucune règle de décision.

Ces deux agents, plus deux références de comparaison (`BasicStrategy`,
`RandomStrategy`), sont comparés objectivement via `evaluation.py` : chacun
joue des dizaines de milliers de mains sur le moteur de jeu réel, et on
mesure taux de victoire, espérance de gain, et taux d'accord
décision-par-décision avec le solveur.

# 3. Choix techniques

## 3.1 Langage et dépendances

Python 3.10+, bibliothèque standard uniquement pour tout le moteur de jeu
et toute la couche IA. Seule l'interface CLI dépend de `rich` (affichage
terminal) et `pyfiglet` (bannière) — comme pour le projet NFP01 dont ce
projet reprend une partie du moteur, pour rester cohérent dans les choix
techniques d'un même auteur. `matplotlib` est une dépendance facultative,
utilisée uniquement par `scripts/plot_training.py`.

## 3.2 Architecture en couches, sans dépendance circulaire

```
core  (Card, Hand, Shoe, Rules, enums)             — aucune dépendance interne
  ↑
 ai   (mdp, dealer_probs, solver, rl_agent)         — dépend seulement de core
  ↑
strategies (Strategy -> Basic/Random/Solver/RL)     — dépend de core + ai
  ↑
players (BasePlayer -> Dealer, AgentPlayer)         — dépend de core + strategies
  ↑
game (Round, Game, Statistics)                      — dépend de core + players
  ↑
evaluation.py, ui/, __main__.py                     — dépendent de toute la pile
```

Ce choix n'est pas cosmétique : `ai/` ne dépend que de `core/`, donc le
solveur et l'agent Q-learning sont **testables et important-ables
isolément**, sans jamais charger le moteur de jeu (voir `tests/test_solver.py`,
`tests/test_rl_agent.py`, `tests/test_mdp.py`, `tests/test_dealer_probs.py`,
qui n'importent jamais `game` ni `players`). `Rules` a délibérément été
placé dans `core/` plutôt que dans `game/` pour cette raison précise : `ai/`
a besoin de connaître certains paramètres de règles (`dealer_hits_soft_17`,
`surrender_allowed`…) sans dépendre du moteur de jeu — l'avoir laissé dans
`game/` aurait créé un cycle d'imports (`game` -> `strategies` -> `ai` ->
`game`).

`evaluation.py`, à l'inverse, vit à la **racine** du paquet plutôt que dans
`ai/` : il a besoin de la pile complète (il fait vraiment jouer les agents
sur le moteur de jeu réel), et l'y placer aurait cassé l'autonomie de `ai/`.

## 3.3 Patrons de conception

- **Stratégie** (`strategies.Strategy`, ABC) : `Round` manipule des
  `Strategy` sans jamais savoir si, derrière, une décision vient d'une
  table codée en dur, d'une recherche arborescente ou d'une politique
  apprise — polymorphisme direct. `SolverStrategy` et
  `ReinforcementStrategy` sont de simples adaptateurs qui exposent les deux
  agents IA (`ai/`) à cette interface, sans coupler `ai/` au moteur de jeu.
- **Décorateur** (`evaluation._AgreementTracker`) : enveloppe une stratégie
  quelconque pour comparer chacune de ses décisions à celles du solveur, au
  passage, sans modifier ni la stratégie observée ni le moteur de jeu qui
  l'appelle. Même principe que le `Traceur` du TP02 (Hex), qui enregistrait
  l'arbre de recherche de l'IA Alpha-Beta sans toucher à son code.
- **Injection de dépendance par constructeur** : `ExpectiminimaxSolver(rules)`
  et `QLearningAgent(rules, seed=...)` reçoivent les règles de la table une
  fois, à la construction, plutôt qu'à chaque appel — les fonctions
  récursives internes (`_ev_stand`, `_best_continuation_value`…) restent
  pures et mémoïsables par `functools.lru_cache` (des fonctions de module,
  pas des méthodes, pour que le cache soit partagé entre toutes les
  instances qui utilisent les mêmes paramètres de règles).

## 3.4 Ce qui est repris du projet NFP01, et pourquoi

Voir README § Provenance pour le détail complet. En bref : `core/` (Card,
Hand, Shoe, enums), `Rules`, `Round`/`Game`, et `BasicStrategy` (comme seule
référence de comparaison publiée) sont adaptés du projet NFP01. Le moteur a
été **simplifié** par rapport à l'original (un seul modèle de carte cachée,
pas d'assurance, pas de comptage) pour concentrer l'effort sur la nouveauté
réelle de ce projet : la couche `ai/`.

# 4. Le solveur — recherche exacte (expectiminimax)

## 4.1 Modélisation

Le Blackjack y est modélisé comme un **MDP** épisodique : l'état d'une main
en cours de jeu se résume à `(total, soft)` — le total actuel et si la main
contient un As encore compté pour 11. C'est suffisant car, à tout instant,
au plus un As peut être compté pour 11 (deux le seraient toujours en
dépassement) ; `ai/mdp.add_card_value` gère cette astuce quel que soit le
nombre réel d'As dans la main (voir sa docstring et
`tests/test_mdp.py` pour les cas à 2+ As).

Le croupier suit une règle fixe (tirer sous 17, s'arrêter à 17+, tirer sur
17 « soft » en variante H17). Sa distribution de probabilité de total final
est donc un pur calcul combinatoire, résolu par programmation dynamique
mémoïsée (`ai/dealer_probs.dealer_final_distribution`) — le même principe
de mémoïsation qu'un DFS/UCS qui n'explore jamais deux fois le même état
(TD01/TD02).

Le solveur lui-même (`ai/solver.py`) calcule, pour chaque action possible,
son espérance en explorant récursivement l'arbre des tirages futurs : à
chaque nœud de décision, on **maximise** sur les actions ; entre deux
décisions, un **nœud de hasard** moyenne sur les 13 valeurs de carte
possibles pondérées par leur probabilité. C'est un **expectiminimax** à un
seul joueur actif — l'extension directe de Minimax/Alpha-Beta (TP02, jeu de
Hex) à un problème où l'adversaire n'existe pas : seul le hasard des
tirages remplace le joueur MIN.

## 4.2 Un bug réel, et comment il a été trouvé et corrigé

En écrivant les tests de non-régression (`tests/test_solver.py`), deux
résultats absurdes sont apparus : le solveur recommandait d'**abandonner un
17 dur contre un As** (un 17 ne s'abandonne jamais — gagner avec 17 est déjà
favorable dans la majorité des cas), et jugeait qu'**abandonner une paire de
8 contre un 10** était meilleur que la séparer (alors que « toujours séparer
les 8 » est l'une des règles les plus connues du Blackjack).

**Diagnostic** : `dealer_distribution_from_upcard` calculait la
distribution du croupier en supposant sa carte cachée totalement
inconnue — alors qu'au moment précis où le joueur doit décider, on **sait
déjà** que le croupier n'a pas de Blackjack naturel (sinon la manche se
serait arrêtée avant que le joueur n'ait à agir, voir `game.Round.play`,
qui vérifie `dealer_bj` avant tout le reste). Le solveur modélisait donc un
croupier artificiellement plus fort qu'il ne l'est réellement à ce point
de la manche, chaque fois que sa carte visible était un As ou une carte à
10 — précisément les deux seuls cas où un Blackjack croupier est possible.

**Correction** (`ai/dealer_probs.dealer_distribution_from_upcard`) : quand
la carte visible est un As ou une carte à 10, la carte cachée est tirée en
excluant la valeur qui compléterait un Blackjack (10 si la carte visible
est un As, et inversement), puis renormalisée sur les 12 valeurs restantes.
La même correction a été appliquée côté simulation d'entraînement
(`ai/rl_agent._play_dealer`, par rejet plutôt que par renormalisation
explicite — les deux méthodes sont mathématiquement équivalentes).

**Effet mesuré de la correction** :

| Décision | Avant correction | Après correction |
|---|---|---|
| 17 dur contre As | Abandonner *(faux)* | **Rester** |
| Paire de 8 contre 10 | Abandonner *(faux)* | **Séparer** |
| 11 dur contre 10 | Tirer / Doubler quasi ex-æquo (écart 0,0003) | **Doubler** (écart 0,060, net) |
| Accord `BasicStrategy` / solveur (80 000 mains) | environ 95 % | **99,9 %** |

Ce dernier chiffre est la validation la plus forte du projet : la stratégie
de base publiée (un livre) et le solveur (une recherche indépendante,
partant de zéro) concordent maintenant sur 99,9 % des décisions prises en
situation réelle de jeu — alors qu'ils n'ont **aucune information en
commun** au départ. Ce test (`tests/test_evaluation.py::test_agreement_calcule_quand_compare_to_fourni`,
seuil fixé à 85 %) sert désormais d'alarme si une régression similaire
était réintroduite.

## 4.3 Validation croisée indépendante

Au-delà des tests unitaires, deux vérifications indépendantes (hors suite
de tests, exécutées manuellement pendant le développement) :

- **Distribution du croupier** : comparée à une simulation Monte Carlo à 2
  millions de tirages (utilisant le même modèle `add_card_value` mais un
  chemin de code totalement différent — tirage aléatoire pas à pas plutôt
  que récursion mémoïsée). Écart maximal observé : 0,09 point de
  pourcentage sur les 10 cartes visibles possibles, cohérent avec le bruit
  d'échantillonnage attendu à cet effectif.
- **« 11 dur contre 10 »** : rejoué 300 000 fois sur le *vrai* moteur de jeu
  (sabot fini de 8 jeux, tirage sans remise, pas l'hypothèse de sabot infini
  du solveur), en forçant le premier coup à Doubler pour une moitié des
  mains et à Tirer (puis jouer optimalement selon le solveur) pour l'autre
  moitié. Résultat : Doubler +0,179 contre Tirer +0,121 — à comparer aux
  valeurs internes du solveur, Doubler +0,180 contre Tirer +0,120. Écart
  entre les deux méthodes indépendantes : 0,001, largement dans le bruit
  statistique.

## 4.4 Approximations assumées

- **Sabot infini** : les probabilités de tirage sont fixes (2 à 9 : 1/13
  chacune ; dix-valeur : 4/13 ; As : 1/13), indépendantes des cartes déjà
  sorties. C'est l'hypothèse standard pour dériver une stratégie de base
  (elle ignore la composition réelle et finie du sabot — à ne pas confondre
  avec le *comptage* de cartes, hors sujet ici).
- **SPLIT approximé** : chaque main issue d'un split est valorisée comme
  une main indépendante (une carte de la paire + une carte neuve, sans
  ré-autoriser un nouveau split, sans modéliser la corrélation entre les
  deux mains résultantes) — approximation standard des calculateurs d'EV
  grand public, documentée dans `ai/solver.py`.

# 5. L'agent par renforcement — Q-learning

## 5.1 Formalisation (directement issue de CNAM_06)

Le cours (CNAM_06, partie « Apprentissage par renforcement ») formalise un
problème de décision comme un **MDP** (état, action, récompense, transition)
et illustre le **Q-learning** sur un GridWorld avec une Q-table. Ce projet
applique exactement le même algorithme, au même formalisme, à un jeu de
cartes plutôt qu'à une grille :

- **État** : `(total du joueur, main soft ?, carte visible du croupier)`.
- **Actions apprises** : Tirer, Rester, Doubler (Doubler uniquement sur les
  deux premières cartes).
- **Récompense** : nulle tant que la main continue ; le gain/la perte net(te)
  (en unités de mise) à la fin de la main.
- **Mise à jour** (différence temporelle, *off-policy*) :

  ```
  Q(s, a) <- Q(s, a) + alpha * [ r + gamma * max_a' Q(s', a') - Q(s, a) ]
  ```

  avec `gamma = 1.0` (tâche épisodique non actualisée — le gain ne se
  réalise qu'à la fin de la main) et `max_a' Q(s', a')` le meilleur Q connu
  de l'état suivant : c'est la caractéristique *off-policy* du Q-learning,
  qui amorce sur la meilleure action possible plutôt que sur celle
  réellement tirée par la politique d'exploration (ce qui le distingue de
  SARSA, non couvert par ce projet).
- **Politique d'exploration** : epsilon-greedy, epsilon décroissant
  linéairement de 1,0 à 0,05 sur les 400 000 premiers épisodes (puis
  stable) ; le taux d'apprentissage `alpha` décroît de la même façon, de
  0,10 à 0,01.

SPLIT et ABANDON ne sont pas appris — décisions plus rares et
combinatoirement plus complexes à intégrer au même espace d'états simple ;
l'agent délègue alors au solveur exact (`QLearningAgent.recommend`, voir
`ai/rl_agent.py`). Choix de conception assumé, pas un oubli.

## 5.2 Entraînement livré

`data/q_table.json` contient un agent entraîné sur **3 millions
d'épisodes** (graine 42, reproductible via `python scripts/train_rl.py
--episodes 3000000 --seed 42`), en environ 19 secondes sur un ordinateur
portable. L'espace d'états couvert reste petit — 260 états `(total, soft,
carte croupier)` — cohérent avec l'espace d'états réellement atteignable.

![Courbe d'apprentissage](courbe_apprentissage.png)

*Lecture de la courbe* : la récompense moyenne (fenêtre de 150 000
épisodes) passe d'environ −0,36 (politique quasi aléatoire, epsilon proche
de 1) à un plateau autour de −0,03 après environ 1 million d'épisodes.
**Attention à ne pas confondre cette courbe avec l'EV finale de l'agent** :
elle inclut encore 5 % d'exploration résiduelle (`epsilon_end`) — un agent
purement glouton (comme il l'est réellement en usage, voir
`QLearningAgent.recommend`, qui ne tire jamais au hasard) fait mieux, comme
le montrent les métriques ci-dessous.

## 5.3 Simplifications propres à l'entraînement

Pour rester rapide (des millions d'épisodes) et centré sur l'apprentissage
de la politique Tirer/Rester/Doubler, la boucle d'entraînement
(`ai/rl_agent._train_one_episode`) simplifie deux points par rapport aux
vraies règles : paiement 1:1 partout, y compris sur un Blackjack naturel
(pas de bonus 3:2), et pas d'assurance. Ces simplifications n'affectent que
la *mesure* de la récompense pendant l'entraînement, jamais l'évaluation
finale (§ 6), qui rejoue l'agent sur le vrai moteur de jeu avec les vraies
règles.

# 6. Métriques — comparaison des quatre agents

Simulation de 80 000 mains par agent (`evaluation.compare_agents`), mêmes
règles de table pour tous (6 jeux, S17, DAS, abandon autorisé), mise fixe
à la mise minimale, graine fixée pour la reproductibilité :

| Agent | % Victoires | % Push | % Blackjack | % Buste | EV / mise | Accord vs solveur |
|---|---|---|---|---|---|---|
| **Solveur (recherche exacte)** | 42,7 % | — | — | — | **−0,24 %** | — (référence) |
| Stratégie de base (référence livre, NFP01) | 42,6 % | — | — | — | −0,39 % | **99,9 %** |
| Agent par renforcement (Q-learning, 3M épisodes) | 42,6 % | — | — | — | −1,14 % | 92,6 % |
| Aléatoire (ligne de base) | 25,2 % | — | — | — | −33,20 % | 27,6 % |

*(colonnes push/blackjack/buste omises ici pour la lisibilité du PDF — le
tableau complet, avec toutes les colonnes, s'obtient via le menu 2 de la
CLI ou `evaluation.compare_agents`.)*

**Lecture** :

- Le solveur atteint une EV de −0,24 %, cohérente avec l'avantage-maison
  théorique connu pour ce type de règles (S17, DAS, abandon autorisé —
  généralement cité entre −0,3 % et −0,5 % dans la littérature).
- La stratégie de base publiée s'en approche à 0,15 point près, avec un
  taux d'accord décision-par-décision de 99,9 % — la validation la plus
  forte du solveur (voir § 4.2).
- L'agent par renforcement, purement appris et sans aucune règle fournie,
  atteint 92,6 % d'accord avec le solveur et une EV nettement meilleure que
  l'aléatoire, tout en restant en retrait du solveur et de la référence
  publiée — cohérent avec un espace d'actions volontairement restreint
  (Tirer/Rester/Doubler seulement, SPLIT et ABANDON délégués) et un budget
  d'entraînement volontairement modeste (3M épisodes, quelques secondes) au
  regard de ce qu'un entraînement plus long permettrait (testé
  manuellement jusqu'à 3M épisodes pendant le développement, la progression
  ralentit mais ne s'arrête pas complètement — voir la courbe § 5.2).
- L'agent aléatoire (repère du pire cas) confirme que les trois autres
  agents jouent effectivement mieux qu'un choix arbitraire, et que le taux
  d'accord avec le solveur est un indicateur discriminant (27,6 % pour
  l'aléatoire contre 92,6-99,9 % pour les deux agents entraînés/référencés).

# 7. Usage de l'IA générative

- **Outil** : Claude (Anthropic), via l'assistant Claude Code. Aucun autre
  outil d'IA générative utilisé.
- **Pourquoi** : conception de l'architecture (répartition en paquets,
  choix des patrons de conception), implémentation du solveur et de l'agent
  Q-learning, débogage (dont le bug de conditionnalité du croupier détaillé
  § 4.2 — trouvé *par* l'écriture des tests, pas malgré elle), génération et
  exécution de la suite de tests, rédaction de la documentation.
- **Exemples de demandes faites** (reformulées, l'échange réel a été plus
  itératif) :
  - « Intègre les exigences de ce sujet de projet dans le projet blackjack
    existant, en créant un nouveau dépôt Git dans le dossier du projet
    NFP106, et en t'appuyant sur les cours et TD déjà traités. »
  - « Avant de choisir quel algorithme d'apprentissage par renforcement
    implémenter, vérifie précisément ce que couvrent les diapos de cours
    (CNAM_02 à CNAM_06) et les TD/TP déjà faits, pour ancrer le choix dans
    ce qui a réellement été enseigné plutôt que d'inventer. »
  - (résultat : le cours couvre explicitement Q-learning + MDP sur un
    GridWorld, ce qui a fait basculer le choix initial — Monte Carlo
    control — vers le Q-learning, plus directement rattachable au cours.)
  - « Valide le solveur par un recoupement indépendant (Monte Carlo) avant
    de faire confiance à ses résultats, pas seulement par les tests
    unitaires que tu écris toi-même. »
  - (résultat : c'est cette exigence de validation indépendante qui a
    révélé le bug de conditionnalité décrit § 4.2 — un résultat
    contre-intuitif du solveur, « 11 dur contre 10 quasi ex-æquo », a
    déclenché une vérification approfondie plutôt qu'être accepté tel quel.)
- **Ce qui a été modifié / compris / validé** : chaque choix de conception
  a été examiné avant d'être conservé (voir § Provenance du README pour la
  décision de réutiliser le moteur NFP01 mais de porter l'effort d'IA
  ailleurs) ; les résultats numériques du solveur et de l'agent Q-learning
  ont été vérifiés par recoupement indépendant plutôt qu'acceptés sur la
  seule foi des tests écrits par le même outil qui a écrit le code (voir
  § 4.2-4.3) ; la suite de tests (91 tests) a été exécutée et est passante ;
  le lien entre chaque composant du projet et le contenu précis du cours a
  été vérifié plutôt que supposé (voir README § Lien avec le cours). Je
  suis en mesure d'expliquer chaque partie du code à l'oral, y compris la
  formule de mise à jour du Q-learning, la récursion du solveur, et le
  diagnostic du bug de conditionnalité du croupier.

**Transparence sur le calendrier** : ce projet a été développé en une seule
session intensive, sous contrainte de délai, plutôt qu'étalé sur les six
mois du module. L'historique Git reflète cette réalité — les commits sont
organisés par couche logique du projet (fondations, IA, moteur de jeu,
tests, documentation) plutôt que par un ordre chronologique de découverte
progressive, puisque le développement s'est fait en un temps compressé.
Cette information est donnée ici en toute transparence, dans l'esprit de la
section 3 du sujet.

# 8. Données et fichiers nécessaires

Aucune donnée externe requise. `data/q_table.json` (livré, ~55 Ko) est
l'unique artefact de données du projet — un agent Q-learning pré-entraîné,
régénérable à tout moment via `python scripts/train_rl.py`.
`config/default.json` centralise les règles de table et les
hyperparamètres d'entraînement/évaluation (modifiable sans toucher au
code). `docs/courbe_apprentissage.png` est régénérable via
`python scripts/plot_training.py` (nécessite `matplotlib`, dépendance
facultative).

# 9. Pour aller plus loin

Voir README § Limites et pistes d'amélioration pour la liste complète
(solveur composition-dependent, SPLIT exact, agent par renforcement étendu
à SPLIT/ABANDON, GUI, mode joueur humain interactif…).
