# Support de soutenance — Blackjack IA

> Durée cible : 20-25 minutes de présentation (dont maximum 5 minutes de
> démo), puis 5-10 minutes de questions/réponses. Structure calquée sur
> §5 du sujet. Chaque section ci-dessous correspond à un bloc de la
> présentation (diapo(s) + notes pour l'oral) ; à adapter en diaporama
> (Google Slides / PowerPoint / Keynote) en gardant ce découpage.

---

## 1. Introduction, contexte et objectif (≈ 2 min)

**À dire** : Le sujet du module NFP106 demandait un projet libre où l'IA
représente au moins 70 % du travail. J'ai choisi le Blackjack parce que
c'est un problème de décision sous incertitude bien connu, dont la solution
optimale est publiée — ce qui permet de *vérifier* mes agents contre une
référence externe, pas seulement de les regarder jouer et espérer que
c'est bon.

**Objectif** : construire et comparer objectivement deux agents IA de
nature complètement différente :
- un **solveur** qui *calcule* la décision optimale par recherche exacte,
- un **agent qui l'*apprend*** par renforcement, en jouant des millions
  de mains contre lui-même, sans jamais recevoir la solution.

**Un mot sur la provenance** (transparence, à assumer à l'oral sans
détour) : le moteur de jeu (cartes, règles, déroulement d'une manche) est
repris et adapté d'un projet que j'ai fait dans un autre module (NFP01,
POO, même CNAM). Ce que j'ai construit *pour ce projet-ci*, c'est le
paquet `ai/` — le solveur et l'agent par renforcement — qui n'existait pas
avant. Je le dis d'emblée pour ne pas laisser planer d'ambiguïté.

---

## 2. Les diverses étapes du projet (≈ 2-3 min)

**À dire**, dans l'ordre réel de construction (voir aussi l'historique Git) :

1. Récupération et adaptation du moteur de jeu existant (cartes, main,
   sabot, règles, déroulement d'une manche) — simplifié par rapport à
   l'original pour se concentrer sur la nouveauté.
2. Modélisation du Blackjack comme un problème de décision sous incertitude
   (état = total/soft/carte croupier) — le socle partagé par les deux agents.
3. Construction du **solveur** : distribution du croupier par programmation
   dynamique mémoïsée, puis recherche récursive (expectiminimax) de
   l'action d'espérance maximale.
4. Construction de l'**agent Q-learning** : formalisation MDP, boucle
   d'entraînement en auto-jeu, politique epsilon-greedy.
5. **Écriture des tests** — étape qui a directement révélé un bug réel
   (voir § 5, c'est un bon moment pour le raconter avec un peu de détail,
   ça montre une vraie démarche d'ingénieur, pas juste « ça marche »).
6. Harnais de comparaison (`evaluation.py`) et CLI.
7. Documentation et préparation de la soutenance.

---

## 3. Démonstration (≈ 5 min max)

**Plan de démo** (`python -m blackjack_ia`) :

1. **Menu 4 — Interroger le solveur** : saisir une main connue (ex. 10,6
   contre 10) → montrer le panneau d'espérances, expliquer en une phrase
   pourquoi Abandonner gagne ici.
2. **Menu 1 — Regarder un agent jouer** : 2-3 manches avec le solveur,
   commenter une décision en direct.
3. **Menu 2 — Comparer les agents** : lancer une simulation (quelques
   milliers de mains suffisent pour la démo, le tableau du README utilise
   80 000) → montrer le tableau de métriques, pointer l'EV et le taux
   d'accord avec le solveur.
4. *(Optionnel si le temps le permet)* Montrer `docs/courbe_apprentissage.png`
   et commenter la forme de la courbe (apprentissage rapide puis plateau).

**Filet de sécurité** : si une démo en direct plante ou prend du temps,
avoir les captures d'écran / le tableau du README sous la main.

---

## 4. Présentation technique et architecture (≈ 6-7 min)

**Architecture en couches** (dessiner ou montrer le schéma du README) :
`core` (fondations, sans dépendance) → `ai` (solveur + Q-learning, ne
dépend que de `core`) → `strategies` (adaptateurs, polymorphisme) →
`players`/`game` (moteur de jeu) → `evaluation.py`/CLI (tout le reste).

**Points à expliquer clairement, car probablement questionnés** :

- **Pourquoi `Rules` est dans `core/` et pas `game/`** : pour éviter un
  cycle d'imports (`ai` a besoin de connaître certaines règles sans
  dépendre du moteur de jeu).
- **Le solveur, pas à pas** : la distribution du croupier (calcul
  combinatoire mémoïsé) ; puis la récursion maximisant sur les actions
  avec des nœuds de hasard entre deux décisions — un **expectiminimax**,
  extension de Minimax/Alpha-Beta (vu en TP02 sur le jeu de Hex) à un
  problème sans adversaire, seulement du hasard.
- **L'agent Q-learning, pas à pas** : état = (total, soft, carte
  croupier) ; formule de mise à jour `Q(s,a) += alpha * (r + gamma *
  max_a' Q(s',a') - Q(s,a))` ; epsilon-greedy ; **c'est l'algorithme vu en
  cours (CNAM_06, GridWorld)**, appliqué ici à un jeu de cartes.
- **Pourquoi deux agents plutôt qu'un** : pour pouvoir *comparer* — le
  solveur sert de référence exacte pour juger la qualité de ce que l'agent
  a appris (taux d'accord décision-par-décision), une mesure qui n'existerait
  pas avec un seul agent.
- **Patrons de conception** : Stratégie (polymorphisme — le moteur ne sait
  jamais quel agent décide), Décorateur (`_AgreementTracker`, même
  principe que le `Traceur` du TP02).

---

## 5. Validation, tests et robustesse (≈ 3-4 min)

**À raconter comme une histoire, pas comme une liste** — c'est le moment
le plus fort de la présentation :

> « En écrivant les tests du solveur, je suis tombé sur un résultat
> absurde : il recommandait d'abandonner un 17, ce qui ne se fait
> jamais. En creusant, j'ai trouvé que le calcul de la force du croupier
> ne tenait pas compte d'un fait qu'on connaît déjà au moment où le joueur
> doit décider : le croupier n'a *pas* de Blackjack (sinon la partie se
> serait arrêtée avant). Une fois corrigé, tout s'est aligné : la
> stratégie de base publiée et mon solveur, qui partent de zéro
> l'un par rapport à l'autre, sont d'accord sur 99,9 % des décisions. »

Mentionner aussi : 91 tests automatisés (`pytest` / `unittest`),
validation croisée indépendante par simulation Monte Carlo (2 millions de
tirages pour la distribution du croupier, 300 000 mains sur le vrai moteur
de jeu pour un cas limite précis).

---

## 6. Discussion, limites, axes d'amélioration (≈ 2-3 min)

Voir README « Limites et pistes d'amélioration » pour la liste complète —
en présenter 3-4, pas toute la liste : hypothèse de sabot infini (pas de
comptage de cartes possible avec ce solveur), SPLIT approximé, agent par
renforcement limité à Tirer/Rester/Doubler (Séparer/Abandonner délégués au
solveur), pas de GUI.

**Contributions** : deux agents IA construits et validés indépendamment
l'un de l'autre plutôt qu'un seul ; un vrai bug trouvé et corrigé
méthodiquement, avec preuve de correction (pas juste « corrigé, ça marche
maintenant ») ; un harnais de comparaison objectif et reproductible.

---

## 7. Ce que cela m'a apporté (≈ 2 min)

À personnaliser, mais idées à développer :
- Comprendre par la pratique la différence entre « résoudre par recherche »
  et « résoudre par apprentissage » — pas seulement en théorie.
- L'importance de valider un résultat d'IA par un moyen indépendant du code
  qui l'a produit (le bug du § 5 ne se serait jamais vu sans ça).
- **Transposable en entreprise** : la même distinction (règle calculée
  explicitement vs modèle appris) se retrouve partout — un moteur de
  tarification calculé à la main vs un modèle de scoring appris ; savoir
  quand chaque approche est préférable (explicabilité, données
  disponibles, coût de calcul) est une compétence directement utile.

---

## 8. Bibliographie / Références / IA utilisées

- **Cours** : CNAM_02 (recherche non informée/informée), CNAM_03 (recherche
  locale), CNAM_06 (apprentissage automatique — MDP, Q-learning), TD01,
  TD02, TD03, TP02 (Adrien Escourrou, NFP106).
- **Ouvrages / références externes citées dans le code et la doc** :
  Sutton & Barto, *Reinforcement Learning: An Introduction* (Q-learning) ;
  Russell & Norvig, *Artificial Intelligence: A Modern Approach*
  (recherche, MDP) ; littérature de stratégie de Blackjack publiée (Thorp,
  Wong — déjà citée dans le projet NFP01 dont `BasicStrategy` est reprise).
- **IA générative** : Claude (Anthropic), via Claude Code — voir README
  § Usage IA et `docs/documentation.md` § 7 pour le détail complet
  (pourquoi, exemples de prompts, ce qui a été validé).

---

## 9. Ce que j'aurais changé dans l'énoncé (ou pas)

À personnaliser librement à l'oral — pistes possibles à garder ou écarter
selon ce que vous pensez vraiment :
- Le délai de 6 mois est cohérent avec un vrai projet approfondi ; ce
  projet-ci, développé en session compressée, montre que la contrainte de
  temps change surtout la manière de committer (par couche plutôt que par
  découverte progressive), pas la rigueur qu'on peut y mettre.
- Une clarification utile aurait été un exemple de barème détaillé pour la
  section « Si présence d'IA » (§4.5) — les critères sont qualitatifs,
  un exemple concret aiderait à calibrer l'effort de documentation.

---

## Questions probables à préparer

- *Pourquoi le Q-learning plutôt qu'une autre méthode de RL ?* → C'est
  précisément ce qui est enseigné en CNAM_06 (MDP + Q-table sur GridWorld) ;
  j'ai vérifié le contenu exact du cours avant de choisir, plutôt que de
  partir sur Monte Carlo control (envisagé initialement).
- *Pourquoi l'agent par renforcement est-il moins bon que le solveur ?*
  → Espace d'actions volontairement restreint (pas de Séparer/Abandonner
  appris) et budget d'entraînement modeste (3M épisodes) — les deux sont
  des choix de portée assumés, pas des limitations subies.
- *Comment sais-tu que ton solveur est correct ?* → Raconter le § 5
  (bug trouvé, corrigé, revalidé par deux méthodes indépendantes).
- *Le moteur de jeu n'est-il pas juste recopié de ton autre projet ?*
  → Oui pour l'infrastructure (assumé, voir README § Provenance), non pour
  la contribution IA (`ai/` est entièrement nouveau, direction différente
  du projet précédent — recherche/apprentissage plutôt que comptage de
  cartes).
