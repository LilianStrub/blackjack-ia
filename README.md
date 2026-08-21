# Blackjack IA — Solveur exact vs Apprentissage par renforcement

> Projet libre — module **NFP106, Intelligence Artificielle** (Master 1, CNAM,
> Adrien Escourrou). Deux agents IA jouent au Blackjack par deux voies
> radicalement différentes — un **solveur par recherche exacte**
> (expectiminimax mémoïsé) et un **agent par apprentissage par renforcement**
> (Q-learning) — et sont comparés entre eux et à des références de
> comparaison sur des dizaines de milliers de mains simulées.

---

## Sommaire

1. [Présentation](#présentation)
2. [Provenance du moteur de jeu](#provenance-du-moteur-de-jeu)
3. [Fonctionnalités](#fonctionnalités)
4. [Installation](#installation)
5. [Lancement](#lancement)
6. [Exemples d'utilisation](#exemples-dutilisation)
7. [Comment lire et exploiter les résultats](#comment-lire-et-exploiter-les-résultats)
8. [Lien avec le cours](#lien-avec-le-cours)
9. [Architecture du projet](#architecture-du-projet)
10. [Tests](#tests)
11. [Support de soutenance](#support-de-soutenance)
12. [Limites et pistes d'amélioration](#limites-et-pistes-damélioration)
13. [Usage IA](#usage-ia)

---

## Présentation

**Public cible** : toute personne qui a suivi le cours d'IA et se demande à
quoi ressemble, concrètement, la différence entre « calculer » une décision
optimale par recherche et « l'apprendre » par essais/erreurs — illustrée sur
un problème assez petit pour être entièrement compris (le Blackjack), mais
assez riche pour que la différence soit réellement mesurable.

**Problème adressé** : au Blackjack, la « bonne » décision (Tirer, Rester,
Doubler, Séparer, Abandonner) dépend de la main du joueur et de la carte
visible du croupier. Les tables de stratégie qu'on trouve dans les livres
sont *données* — personne, en les lisant, ne voit *comment* elles ont été
obtenues. Ce projet reconstruit cette compétence par deux voies
indépendantes, sans jamais fournir la table en entrée :

- un **solveur** qui *calcule* l'espérance de gain exacte de chaque action
  par recherche récursive dans l'arbre des tirages futurs ;
- un **agent par renforcement** qui *apprend* une politique en jouant des
  millions de mains simulées contre lui-même, sans aucune connaissance
  préalable des règles de décision.

Les deux sont ensuite comparés à une stratégie de base publiée (référence
« humaine ») et à un agent aléatoire (repère du pire cas), sur le vrai
moteur de jeu, avec de vraies métriques (taux de victoire, espérance de gain
par unité misée, taux d'accord décision-par-décision avec le solveur).

---

## Provenance du moteur de jeu

Le moteur de jeu (`core/`, `game/`, la classe `BasicStrategy` de
`strategies/`) est **repris et adapté** du projet **NFP01 « Blackjack »** du
même auteur (dépôt [`LilianStrub/NFP101-2025-2026`](https://github.com/LilianStrub/NFP101-2025-2026),
dossier `blackjack/` — même CNAM, module différent, même professeur). C'est
assumé et documenté ouvertement plutôt que dissimulé, pour deux raisons :

1. **Honnêteté** : prétendre avoir réécrit de zéro un moteur de Blackjack
   déjà construit et testé dans un autre module serait malhonnête.
2. **Ce que ce projet ajoute réellement** : la contribution de *ce* projet
   n'est pas le moteur de jeu (infrastructure nécessaire mais qui n'est pas
   de l'IA), mais tout le paquet `ai/` — le solveur par recherche exacte et
   l'agent par apprentissage par renforcement, qui n'existaient pas dans le
   projet NFP01 (celui-ci se limitait à des tables de stratégie et de
   comptage de cartes codées en dur, aucune recherche ni aucun
   apprentissage). C'est délibéré : ce projet part dans une direction
   différente du précédent (recherche + apprentissage plutôt que comptage
   de cartes), pour ne pas se contenter de refaire la même chose sous un
   autre nom de module.

Ce qui a été **repris tel quel ou presque** : `Card`, `Hand`, `Shoe`, les
énumérations, la classe `Rules`, l'orchestration `Round`/`Game`, la classe
`BasicStrategy` (utilisée ici uniquement comme **référence de comparaison**
publiée, jamais comme la contribution IA du projet).

Ce qui est **entièrement nouveau** : tout le paquet `ai/` (`mdp.py`,
`dealer_probs.py`, `solver.py`, `rl_agent.py`), `evaluation.py`, la classe
`AgentPlayer`, `RandomStrategy`, les adaptateurs `SolverStrategy` /
`ReinforcementStrategy`, la CLI, les scripts d'entraînement, et l'intégralité
des tests.

Ce qui a été **volontairement laissé de côté** par rapport au moteur NFP01
(portée réduite pour se concentrer sur la prise de décision — voir
« Limites ») : les 7 systèmes de comptage de cartes, l'assurance, la variante
« sans carte cachée » (ENHC), la sauvegarde de profil joueur, la musique
d'ambiance.

---

## Fonctionnalités

- **Solveur par recherche exacte** (`ai/solver.py`) : calcule, pour n'importe
  quelle main, l'espérance de gain de chaque action possible et recommande
  la meilleure — sans lire aucune table.
- **Agent par apprentissage par renforcement** (`ai/rl_agent.py`,
  Q-learning) : apprend à jouer en simulant des millions de mains contre
  lui-même, politique d'exploration epsilon-greedy, sans connaissance
  préalable des règles de décision. Un modèle pré-entraîné (3 millions
  d'épisodes) est livré dans `data/q_table.json`.
- **Deux références de comparaison** : `BasicStrategy` (table publiée,
  reprise du projet NFP01) et `RandomStrategy` (choix uniformément
  aléatoire, repère du pire cas).
- **Moteur de jeu complet** : Tirer, Rester, Doubler, Séparer, Abandonner ;
  sabot multi-jeux avec carte de coupe et remélange automatique ; règles
  paramétrables (S17/H17, DAS, etc. — `config/default.json`).
- **CLI interactive** (`python -m blackjack_ia`), quatre modes :
  1. **Regarder un agent jouer** — manches commentées en temps réel.
  2. **Comparer les agents** — simulation en masse (nombre de mains au
     choix), tableau de métriques (taux de victoire, EV, taux d'accord
     avec le solveur…).
  3. **Entraîner l'agent par renforcement** — depuis zéro, avec suivi de
     la progression, sauvegarde automatique dans `data/q_table.json`.
  4. **Interroger le solveur** — saisir une main et la carte du croupier
     au clavier, obtenir l'action recommandée *et* le détail de
     l'espérance de chaque option envisagée.
- **Scripts autonomes** (`scripts/`) : `train_rl.py` (entraînement
  scriptable, arguments en ligne de commande) et `plot_training.py` (trace
  la courbe d'apprentissage en PNG, `docs/courbe_apprentissage.png`).
- **Journalisation** dans `logs/blackjack_ia.log`.
- **91 tests automatisés** (`unittest`, stdlib uniquement).

### Améliorations et bonus par rapport aux exigences minimales

- Deux agents IA de nature complètement différente plutôt qu'un seul
  (recherche exacte *et* apprentissage), comparés objectivement entre eux.
- Validation croisée indépendante du solveur (simulation Monte Carlo à 2
  millions de tirages, EV mesurée sur 300 000 mains via le vrai moteur de
  jeu) — voir `docs/documentation.md` § Métriques.
- Courbe d'apprentissage visualisée (`docs/courbe_apprentissage.png`).
- Mode interactif d'interrogation du solveur avec détail des espérances
  (pas seulement l'action recommandée).
- Scripts d'entraînement/tracé indépendants de la CLI (reproductibilité).

---

## Installation

Python 3.10 ou plus requis.

```bash
git clone <url-du-dépôt> blackjack-ia
cd blackjack-ia
pip install -e .            # installe rich + pyfiglet (seules dépendances d'exécution)
pip install -e ".[dev]"     # + pytest, pour les tests
```

Aucune autre dépendance n'est nécessaire pour jouer, entraîner ou évaluer
les agents — tout le moteur de jeu et toute la couche IA reposent
uniquement sur la bibliothèque standard de Python. Seule
`scripts/plot_training.py` (facultatif, pour retracer la courbe
d'apprentissage) utilise `matplotlib` (`pip install -e ".[viz]"`).

---

## Lancement

```bash
python -m blackjack_ia        # menu interactif (ou `blackjack-ia` après pip install -e .)
```

Réentraîner l'agent par renforcement en dehors de la CLI (reproductible) :

```bash
python scripts/train_rl.py --episodes 3000000 --seed 42
```

Retracer la courbe d'apprentissage à partir d'une Q-table sauvegardée :

```bash
python scripts/plot_training.py
```

---

## Exemples d'utilisation

**Interroger le solveur** (menu 4) — main 10♠6♥ contre un 10 visible :

```
╭───────── Solveur — détail de la décision ──────────╮
│ Main : 10♠ 6♥  (16)   Carte visible croupier : 10♣  │
│                                                      │
│ -> Abandonner   EV = -0.5000                         │
│    Tirer        EV = -0.5398                         │
│    Rester       EV = -0.5404                         │
│    Doubler      EV = -1.0797                         │
│                                                      │
│ Action recommandée : Abandonner                      │
╰──────────────────────────────────────────────────────╯
```

**Comparer les agents** (menu 2, 80 000 mains) :

| Agent | % Victoires | EV / mise | Accord vs solveur |
|---|---|---|---|
| Solveur (recherche exacte) | 42.7 % | **−0.24 %** | — |
| Stratégie de base (référence livre) | 42.6 % | −0.39 % | 99.9 % |
| Agent par renforcement (Q-learning, 3M épisodes) | 42.6 % | −1.14 % | 92.6 % |
| Aléatoire (ligne de base) | 25.2 % | −33.20 % | 27.6 % |

*(vidéo de démonstration : à ajouter — enregistrer un passage en revue des
quatre modes de la CLI, ~5 minutes, voir la section démo de l'oral)*

---

## Comment lire et exploiter les résultats

Chaque mode répond à une question différente ; voici ce que chacun apporte
concrètement, au-delà du nombre affiché à l'écran.

**Menu 4 (interroger le solveur) — un conseil jouable à une vraie table.**
Le panneau donne l'EV de *chaque* action envisageable sur *votre* main
précise, pas une moyenne. L'action recommandée (flèche `->`) est celle à
jouer : l'écart entre deux EV vous dit aussi *à quel point* une erreur
coûterait cher (ex. jouer « Tirer » au lieu de « Abandonner » sur 16 contre 10
coûte environ 4 % de mise en plus par manche, sur la durée). C'est l'usage le
plus direct du projet : n'importe qui peut taper sa main et repartir avec une
décision optimale, sans rien connaître de l'algorithme derrière.

**Menu 2 (comparer les agents) — juger objectivement une politique de jeu.**
Deux nombres à retenir :
- **EV / mise** mesure la perte moyenne réelle par manche jouée (le casino a
  toujours un avantage structurel — une EV proche de 0, par ex. -0.2 à
  -0.5 %, est déjà un excellent résultat, pas un signe d'échec).
- **Accord vs solveur** mesure, décision par décision, à quel point une
  politique *apprise* (l'agent Q-learning) ou *publiée* (la stratégie de
  base) se rapproche de la politique *calculée exactement* (le solveur). Un
  accord de 92 % signifie concrètement qu'1 décision sur ~12 s'écarte de
  l'optimum — c'est ce qui explique l'essentiel de l'écart d'EV entre
  l'agent et le solveur.

À utiliser pour comparer deux entraînements entre eux (plus ou moins
d'épisodes, seed différente), ou pour vérifier qu'un agent n'a pas régressé
après une modification du code.

La simulation demande une **graine du sabot** (Entrée = `123` par défaut) :
avec la même graine et le même nombre de mains, le résultat est
**volontairement identique à chaque lancement** (reproductible — ce sont les
chiffres cités plus haut). Tapez `r` pour tirer une graine différente à
chaque fois et voir varier le résultat d'un lancement à l'autre (utile pour
se convaincre qu'un bon score n'est pas un coup de chance isolé, ou pour
mesurer combien le classement bouge à petit nombre de mains).

**Menu 3 (entraîner) — voir l'apprentissage se stabiliser, pas juste
attendre la fin.** La récompense moyenne affichée à chaque palier doit
d'abord bouger beaucoup (l'agent explore, epsilon est élevé), puis se
stabiliser sous 0 à mesure qu'epsilon décroît. Si elle continue à osciller
fortement en fin d'entraînement, l'agent n'a pas fini de converger —
augmentez le nombre d'épisodes plutôt que de vous fier au dernier chiffre
affiché. Une fois entraîné, le réflexe naturel est menu 2 (mesurer l'écart au
solveur) puis menu 1 (le regarder jouer).

**Menu 1 (regarder un agent jouer) — repérer les décisions
contre-intuitives.** Un agent qui tire sur un total de 16, ou double sur une
main « faible » en apparence, ne se trompe pas : c'est souvent le signe d'une
décision mathématiquement correcte malgré le risque apparent. Le bon réflexe
est de noter la main qui surprend, puis d'aller la vérifier en détail au
menu 4 pour voir *pourquoi* (quelles EV, quel écart) plutôt que d'en rester à
l'impression.

---

## Lien avec le cours

| Notion du cours | Où dans ce projet |
|---|---|
| Recherche non informée / informée, mémoïsation (CNAM_02, TD01/TD02) | `ai/dealer_probs.py` : distribution du croupier par programmation dynamique mémoïsée (`functools.lru_cache`) — même principe qu'un DFS/UCS qui évite de ré-explorer un état déjà visité. |
| Jeux adverses, Minimax/Alpha-Beta (TP02, jeu de Hex) | `ai/solver.py` : extension directe à un problème à un seul joueur actif et à nœuds de hasard (le croupier ne joue jamais *contre* le joueur ; le hasard remplace l'adversaire) — un **expectiminimax**. Le motif Décorateur `_AgreementTracker` (`evaluation.py`) reprend le principe du `Traceur` du TP02 (instrumenter un agent sans le modifier). |
| MDP, Q-learning (CNAM_06, exemple GridWorld) | `ai/rl_agent.py` : le Blackjack y est formalisé comme un MDP (état = total/soft/carte croupier, actions = Tirer/Rester/Doubler, récompense terminale) et résolu par le **même algorithme Q-learning**, appliqué à un jeu de cartes plutôt qu'à une grille. |
| Recherche locale, compromis exploration/exploitation (CNAM_03, TD03) | Lien conceptuel : la décroissance d'epsilon (exploration → exploitation) de l'agent Q-learning est l'analogue, en apprentissage par renforcement, du refroidissement de température du recuit simulé étudié en TD03. |

Voir `docs/documentation.md` pour le détail (architecture, métriques,
usage de l'IA générative).

---

## Architecture du projet

```
blackjack-ia/
├── config/default.json      # règles de la table + hyperparamètres RL/évaluation
├── data/q_table.json        # agent Q-learning pré-entraîné (3M épisodes)
├── docs/                    # documentation.md (+ PDF), courbe d'apprentissage
├── scripts/                 # train_rl.py, plot_training.py
├── src/blackjack_ia/
│   ├── core/                # Card, Hand, Shoe, Rules, enums (immuables)
│   ├── ai/                  # solveur + agent Q-learning (ne dépend que de core/)
│   │   ├── mdp.py           #   modèle de transition (sabot infini)
│   │   ├── dealer_probs.py  #   distribution exacte du croupier (mémoïsée)
│   │   ├── solver.py        #   ExpectiminimaxSolver
│   │   └── rl_agent.py      #   QLearningAgent
│   ├── strategies/          # Strategy (ABC) -> Basic/Random/Solver/Reinforcement
│   ├── players/             # BasePlayer -> Dealer, AgentPlayer
│   ├── game/                # Round, Game, Statistics
│   ├── evaluation.py        # simulation en masse + métriques comparatives
│   ├── ui/                  # affichage terminal (rich)
│   └── __main__.py          # CLI
└── tests/                   # 91 tests (unittest, stdlib)
```

---

## Tests

```bash
python -m unittest discover -s tests -v
# ou, si pytest est installé :
pytest -v
```

91 tests couvrant : les primitives du jeu (Card/Hand/Shoe), le modèle de
transition (`add_card_value`, y compris les cas à plusieurs As), la
distribution du croupier (somme à 1, recoupement Monte Carlo), le solveur
(cas canoniques de stratégie de base, non-régression d'un bug trouvé en
cours de développement — voir `docs/documentation.md` § Métriques),
l'agent Q-learning (reproductibilité, progression de l'apprentissage,
persistance), les adaptateurs de stratégies, le moteur de jeu (règlement
des gains, split, règle du croupier S17/H17, remélange), et le harnais
d'évaluation.

---

## Support de soutenance

Le support de soutenance est versionné dans `docs/` :

- [`Presentation_Blackjack_IA.pptx`](docs/Presentation_Blackjack_IA.pptx) —
  le diaporama (26 diapos, structuré selon §5 du sujet : contexte, démo,
  architecture, les deux agents IA pas à pas, le bug trouvé et corrigé,
  validation, limites, bilan, usage de l'IA, questions) ;
- [`Notes_presentateur.md`](docs/Notes_presentateur.md) — les notes de
  présentateur, une section par diapo (durée indicative, ce qu'il faut dire,
  questions probables et éléments de réponse) ;
- [`presentation.md`](docs/presentation.md) — la version brouillon initiale
  (mêmes idées, format Markdown simple) ayant servi de base au diaporama.

Les deux premiers fichiers sont produits par un script reproductible — pour
les régénérer après modification du contenu :

```bash
pip install python-pptx        # ou : pip install -e ".[dev]"
python docs/generate_slides.py
```

---

## Limites et pistes d'amélioration

- **Hypothèse de sabot infini** pour le solveur et l'entraînement du
  Q-learning (probabilités de tirage fixes, indépendantes des cartes déjà
  sorties) — c'est l'hypothèse standard pour dériver une stratégie de base,
  mais elle ignore la composition réelle et finie du sabot (contrairement au
  comptage de cartes, hors sujet ici). Piste : solveur *composition-
  dependent*, exact sur un sabot fini.
- **SPLIT approximé** : chaque main issue d'un split est traitée comme
  indépendante (une carte de la paire + une carte neuve, sans re-split ni
  corrélation entre les deux mains) — approximation standard des
  calculateurs d'EV, mais pas un calcul exact.
- **Agent par renforcement limité à Tirer/Rester/Doubler** : Séparer et
  Abandonner sont délégués au solveur plutôt qu'appris — l'espace d'états
  déjà appris reste petit (~260 états) ; les intégrer proprement demanderait
  de modéliser des mains corrélées (comme pour SPLIT ci-dessus).
- **Pas d'assurance, pas de variante ENHC (sans carte cachée), pas de
  comptage de cartes** — voir « Provenance » : délibérément hors du champ de
  ce projet, qui porte sur la prise de décision, pas les variantes de règles
  de table (le comptage de cartes était déjà la contribution du projet
  NFP01).
- **Interface uniquement CLI** — pas de GUI ; une visualisation web de la
  courbe d'apprentissage et des arbres de décision serait une suite logique.
- **Pas de mode joueur humain interactif** — le projet est centré sur la
  comparaison d'agents, pas sur le jeu par un humain (bien que l'architecture
  `Strategy`/`BasePlayer` permettrait d'en ajouter un facilement, sur le
  modèle du `HumanPlayer` du projet NFP01).
- **Historique Git compressé dans le temps** — voir § Usage IA : ce projet a
  été développé en une seule session intensive avec Claude Code, sous
  contrainte de délai, plutôt qu'étalé sur plusieurs semaines. Les commits
  sont organisés par couche logique (core, ai, strategies/game, tests,
  documentation…) plutôt que par ordre chronologique naturel d'un
  développement itératif.

---

## Usage IA

Conformément à la section 3 du sujet, l'usage de l'IA générative est
**déclaré ouvertement**.

- **Outil** : Claude (Anthropic) via l'assistant **Claude Code** ; aucun
  autre.
- **Ampleur** : l'intégralité du code, des tests et de la documentation de
  ce projet a été écrite avec l'IA, dans une session de développement
  intensive et **sous ma direction constante** : chaque décision de
  conception (répartition en paquets `core`/`ai`/`strategies`/`game`, choix
  du Q-learning plutôt que d'une autre méthode d'apprentissage par
  renforcement, portée volontairement réduite par rapport au projet NFP01…)
  a été prise explicitement, pas laissée à l'appréciation de l'IA seule.
- **À quoi** : conception de l'architecture, implémentation du solveur et
  de l'agent Q-learning, débogage (notamment un bug réel de conditionnalité
  de la distribution du croupier — voir `docs/documentation.md` § Métriques
  pour le récit complet du diagnostic), génération et exécution des 91
  tests, rédaction de la documentation.
- **Ce que j'ai fait / validé** : choix du sujet (extension du projet NFP01
  vers la recherche et l'apprentissage par renforcement, deux notions du
  cours NFP106), lien explicite avec le contenu du cours (voir § « Lien
  avec le cours » plus haut), exécution effective de la suite de tests (91
  passent), des scripts d'entraînement et d'évaluation avec revue des
  résultats numériques obtenus, validation croisée indépendante du solveur
  par simulation Monte Carlo. Je suis en mesure d'expliquer chaque partie du
  code à l'oral, y compris la formule de mise à jour du Q-learning et la
  récursion du solveur.

Exemples de prompts et détail complet de la démarche : voir
[`docs/documentation.md`](docs/documentation.md) § Usage de l'IA générative.

---

*Projet réalisé dans le cadre du module NFP106 — Intelligence Artificielle
Libre, Master 1, CNAM, 2025-2026.*
