# Notes de présentateur — Soutenance « Blackjack IA »

> Fiche d'accompagnement du diaporama `Presentation_Blackjack_IA.pptx`.
> **Une section par diapo, numérotée.** Les mêmes notes figurent aussi dans le
> volet « Notes » de chaque diapo du PowerPoint (mode Présentateur). Ce fichier
> reste pratique pour réviser ou le garder sous les yeux (téléphone, feuille, 2e écran).

**Objectif global :** ~20 à 25 minutes, dont **5 min maximum de démo**, puis 5-10 min de questions.

**Conseils généraux :**

- Parle avec **tes mots** : ce sont des repères, pas un texte à réciter.
- Regarde le **jury**, pas l'écran. Ralentis sur le bug (§16) et sur les deux agents (§13-14).
- Chaque terme technique a déjà une explication « En clair » sur la diapo : appuie-toi dessus.
- Surveille le temps : environ **1 minute par diapo** en moyenne (la démo et le bug sont les gros morceaux).
- Tu n'es pas obligé de tout dire : si tu es en retard, garde l'essentiel (démo, architecture, bug, bilan).

---
## Diapo 1 — Page de titre

*Durée indicative : ~20 s*

**But de la diapo :** Se présenter, annoncer le sujet en une phrase, donner le plan + la durée.

**Ce que tu peux dire :**

- « Bonjour, je m'appelle Lilian Strub, je présente mon projet du module NFP106, Intelligence Artificielle Libre. »
- « Le projet : deux agents IA qui apprennent à jouer au Blackjack par deux voies complètement différentes — un solveur qui calcule, un agent qui apprend — et que je compare objectivement entre eux. »
- Annoncer le plan et la durée (20-25 min + questions).

---

## Diapo 2 — Au programme

*Durée indicative : ~20 s*

**But de la diapo :** Donner un fil conducteur clair dès le départ.

**Ce que tu peux dire :**

- Lire le plan rapidement, sans s'y attarder — il sert de repère pour le jury.

---

## Diapo 3 — Pourquoi ce projet ?

*Durée indicative : ~1.5 min*

**But de la diapo :** Justifier le choix du sujet et désamorcer la question de provenance avant qu'on la pose.

**Ce que tu peux dire :**

- Le fait de pouvoir vérifier contre une référence publiée est la vraie raison du choix — insister là-dessus plutôt que sur « j'aime le Blackjack ».
- Dire la phrase de provenance calmement, sans se justifier à outrance : c'est un fait assumé, documenté dans le README, pas une faute cachée.

**Si le jury demande :**

- *« Le moteur de jeu n'est-il pas juste recopié de ton autre projet ? »* → Oui pour l'infrastructure (assumé, voir README § Provenance), non pour la contribution IA — ai/ est entièrement nouveau, dans une direction différente du projet précédent (recherche/apprentissage plutôt que comptage de cartes).

---

## Diapo 4 — Deux façons radicalement différentes de jouer

*Durée indicative : ~1.5 min*

**But de la diapo :** Présenter la thèse centrale du projet : comparer, pas juste construire.

**Ce que tu peux dire :**

- Le mot clé est « comparer » : le projet ne se contente pas d'un agent qui joue, il mesure objectivement lequel est le meilleur et pourquoi.

---

## Diapo 5 — Le blackjack en 30 secondes

*Durée indicative : ~45 s*

**But de la diapo :** S'assurer que tout le monde suit, sans s'attarder (le jury connaît probablement déjà le jeu).

**Ce que tu peux dire :**

- Aller vite ici — un rappel, pas un cours de Blackjack.

---

## Diapo 6 — Comment le projet a été construit

*Durée indicative : ~2 min*

**But de la diapo :** Montrer une vraie démarche d'ingénieur, dans l'ordre réel (voir aussi l'historique Git).

**Ce que tu peux dire :**

- Ne pas lire chaque étape mot pour mot — donner le rythme, insister sur le fait que les tests sont venus AVANT la certitude que ça marchait, pas après.

---

## Diapo 7 — Démonstration en direct  (≈ 5 min max)

*Durée indicative : ~15 s (plan) + 5 min (démo)*

**But de la diapo :** Annoncer clairement ce qui va être montré pour que le jury suive facilement.

**Ce que tu peux dire :**

- Énoncer le plan de démo avant de basculer sur le terminal — le jury sait alors à quoi s'attendre.

**À montrer / préparer :** python -m blackjack_ia, dans un terminal déjà ouvert et prêt.

---

## Diapo 8 — Le menu principal

*Durée indicative : inclus dans les 5 min de démo*

**But de la diapo :** Repère visuel si la démo en direct est interrompue.

**Ce que tu peux dire :**

- Utiliser cette diapo seulement en filet de sécurité — sinon rester sur le terminal en direct.

---

## Diapo 9 — Interroger le solveur : un résultat réel

*Durée indicative : inclus dans les 5 min de démo*

**But de la diapo :** Montrer que le solveur explique sa décision, pas seulement qu'il la donne.

**Ce que tu peux dire :**

- Expliquer une phrase : Abandonner a l'EV la moins mauvaise (-0.50), donc c'est l'action recommandée — même si Tirer ou Rester semblent moins définitifs à l'instinct.

---

## Diapo 10 — Comparer les agents : un résultat chiffré

*Durée indicative : inclus dans les 5 min de démo*

**But de la diapo :** Montrer la métrique la plus originale du projet : l'accord avec le solveur.

**Ce que tu peux dire :**

- Le solveur sert de référence exacte : la stratégie de base publiée s'en approche à 99,9 %, l'agent Q-learning à 92,6 % — c'est ce qui explique l'écart d'EV entre les deux.

**Si le jury demande :**

- *« Pourquoi l'agent par renforcement est-il moins bon que le solveur ? »* → Espace d'actions volontairement restreint (pas de Séparer/Abandonner appris, délégués au solveur) et budget d'entraînement modeste (3M épisodes) — des choix de portée assumés, pas des limitations subies.

---

## Diapo 11 — Ce que le projet sait faire

*Durée indicative : ~1 min*

**But de la diapo :** Lister sans détailler — le détail vient dans les diapos suivantes.

**Ce que tu peux dire :**

- Aller vite, cette diapo est un sommaire des capacités, pas une explication.

---

## Diapo 12 — Le code, rangé en étages

*Durée indicative : ~1.5 min*

**But de la diapo :** Montrer une architecture pensée, pas empilée au hasard.

**Ce que tu peux dire :**

- Point clé : ai/ ne dépend que de core/ — le solveur et l'agent sont testables et compréhensibles isolément, sans avoir besoin de comprendre tout le moteur de jeu autour.

**Si le jury demande :**

- *« Pourquoi Rules est-il dans core/ et pas dans game/ ? »* → Pour éviter un cycle d'imports : ai/ a besoin de connaître certaines règles (17 soft, double après split...) sans dépendre du moteur de jeu, qui lui-même dépend des stratégies, qui dépendent de ai/.

---

## Diapo 13 — Expectiminimax : calculer, pas deviner

*Durée indicative : ~2 min*

**But de la diapo :** Montrer la maîtrise technique du solveur — probablement la diapo la plus questionnée.

**Ce que tu peux dire :**

- Insister sur le lien avec Alpha-Beta/Hex du cours : ce n'est pas un algorithme choisi au hasard, c'est l'extension logique de ce qui a été vu en TP02.

---

## Diapo 14 — Apprendre par essais/erreurs

*Durée indicative : ~2 min*

**But de la diapo :** Montrer que l'algorithme du cours a été appliqué et compris, pas copié-collé.

**Ce que tu peux dire :**

- Dire clairement : Séparer et Abandonner ne sont PAS appris (délégués au solveur) — un choix de portée assumé, pas oublié.

---

## Diapo 15 — Pourquoi deux agents plutôt qu'un

*Durée indicative : ~1.5 min*

**But de la diapo :** Montrer des décisions de conception réfléchies, pas prises par hasard.

**Ce que tu peux dire :**

- Le Décorateur est un bon exemple à détailler si le jury pose une question sur les patrons de conception.

---

## Diapo 16 — Un bug réel, trouvé en écrivant les tests

*Durée indicative : ~2.5 min*

**But de la diapo :** LE moment fort de la présentation — montrer une vraie démarche d'ingénieur, pas juste « ça marche ».

**Ce que tu peux dire :**

- Raconter comme une histoire, avec le ton de la découverte : « en écrivant les tests, je suis tombé sur un résultat absurde... »
- Terminer sur le chiffre 99,9 % : deux méthodes indépendantes (un livre, une recherche qui part de zéro) qui n'ont RIEN en commun au départ et qui s'accordent presque parfaitement une fois le bug corrigé.

**Si le jury demande :**

- *« Comment sais-tu que ton solveur est correct maintenant ? »* → Ce test précis sert désormais de non-régression (seuil 85 % d'accord). Et une validation croisée indépendante : simulation Monte Carlo à 2M tirages pour la distribution du croupier (écart max 0,09 point), et 300 000 mains rejouées sur le vrai moteur pour un cas limite (écart entre les deux méthodes : 0,001).

---

## Diapo 17 — 91 tests + deux validations indépendantes

*Durée indicative : ~1.5 min*

**But de la diapo :** Montrer la rigueur de validation, au-delà des tests unitaires classiques.

**Ce que tu peux dire :**

- Insister sur le POURQUOI de la double validation — c'est ce qui distingue une vérification sérieuse d'une suite de tests qui se contente de confirmer ses propres hypothèses.

---

## Diapo 18 — Limites assumées

*Durée indicative : ~1.5 min*

**But de la diapo :** Montrer une conscience claire du périmètre — présenter 3-4 limites, pas toute la liste.

**Ce que tu peux dire :**

- Choisir les limites à développer selon le temps restant plutôt que de toutes les lire.

---

## Diapo 19 — Pistes pour aller plus loin

*Durée indicative : ~1 min*

**But de la diapo :** Montrer que le projet a une suite pensée, pas juste « c'est fini, plus rien à ajouter ».

**Ce que tu peux dire :**

- Rester bref — une piste développée vaut mieux que cinq citées sans explication.

---

## Diapo 20 — Ce que j'en retire — et l'entreprise

*Durée indicative : ~1.5 min*

**But de la diapo :** Répondre explicitement à « ce que ça vous a apporté » et « mis en œuvre en entreprise » (attendus du sujet).

**Ce que tu peux dire :**

- Personnaliser avec ses propres mots plutôt que réciter — c'est la partie la plus personnelle de la présentation.

---

## Diapo 21 — Usage de l'IA générative — déclaré ouvertement

*Durée indicative : ~1.5 min*

**But de la diapo :** Répondre à l'exigence de déclaration explicite de l'IA (§3 du sujet) — être prêt à en discuter en détail.

**Ce que tu peux dire :**

- Ton assumé, pas gêné : l'usage est déclaré, encadré, et je peux expliquer n'importe quelle ligne de code si on me le demande.

**Si le jury demande :**

- *« Peux-tu expliquer telle partie du code sans l'IA ? »* → Oui — proposer spontanément d'expliquer la récursion du solveur ou la formule de mise à jour du Q-learning au tableau si le jury le demande.

---

## Diapo 22 — Sources

*Durée indicative : ~30 s*

**But de la diapo :** Montrer les sources externes utilisées, au-delà du cours.

**Ce que tu peux dire :**

- Lire rapidement, cette diapo sert surtout de référence si le jury demande une source précise.

---

## Diapo 23 — Ce que j'aurais changé (ou pas)

*Durée indicative : ~45 s*

**But de la diapo :** Répondre à un point explicitement attendu par le sujet (§5) — rester factuel, pas critique.

**Ce que tu peux dire :**

- Ton constructif, pas revendicatif — c'est un retour d'expérience, pas une plainte.

---

## Diapo 24 — En résumé

*Durée indicative : ~30 s*

**But de la diapo :** Terminer sur une note claire et positive avant les questions.

**Ce que tu peux dire :**

- Parler lentement ici — c'est la dernière chose que le jury retient avant les questions.

---

## Diapo 25 — Questions

*Durée indicative : 5 à 10 min*

**But de la diapo :** Échange avec le jury.

**Ce que tu peux dire :**

- Rester silencieux et écouter la question en entier avant de répondre.
- Si une question touche un point déjà préparé (voir les « Si le jury demande » de chaque diapo), y répondre directement et concrètement.
- S'il ne reste plus de questions, remercier le jury et conclure sobrement.

---

## Diapo 26 — Tableau de métriques complet (80 000 mains)

*Durée indicative : à n'afficher que si on te le demande*

**But de la diapo :** Diapo de secours pour les questions techniques sur les métriques.

**Ce que tu peux dire :**

- Ne pas la présenter d'office — seulement si le jury demande le détail des colonnes push/blackjack/buste.

---
