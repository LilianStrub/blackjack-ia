# ###############  CODE IA (Claude / Claude Code)  ###############
"""Génère le diaporama de soutenance (.pptx) + les notes de présentateur (.md).

Conforme aux sections 5 (structure du support oral) et 6 (grille de l'oral)
du sujet NFP106. Diaporama pensé pour un jury qui connaît l'IA mais pas
forcément le détail du Blackjack : chaque terme technique (expectiminimax,
Q-learning, MDP, epsilon-greedy...) est expliqué « en clair » sur la diapo.

Même style que le diaporama du projet NFP01 (module différent, même
auteur) dont ce fichier s'inspire directement : fond foncé sobre, accent or
discret, sur-titre (« eyebrow ») en petites capitales espacées, séparateurs
fins, numéros de page. Réutilise volontairement le même moteur de rendu
python-pptx (les fonctions `add_*_slide` sont identiques à quelques libellés
près) pour deux raisons : cohérence visuelle entre les deux soutenances du
même auteur, et parce que ce moteur a déjà fait ses preuves.

Deux sorties :
  - docs/Presentation_Blackjack_IA.pptx      (les diapos, SANS notes intégrées)
  - docs/Notes_presentateur.md               (le discours, une section par diapo)

Usage :
    pip install python-pptx          # ou : pip install -e ".[dev]"
    python docs/generate_slides.py

Tout le code de ce fichier a été généré avec l'IA Claude (Claude Code), sous la
direction de l'étudiant — cf. README §Usage IA et docs/documentation.md §7.
"""
# ################################################################
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# --- Palette sobre & professionnelle -------------------------------------
BG = RGBColor(0x0C, 0x1F, 0x19)        # vert très foncé (presque charbon)
PANEL = RGBColor(0x08, 0x16, 0x11)     # panneau (maquettes, archi)
GOLD = RGBColor(0xC8, 0xA2, 0x4B)      # or laiton, discret
TEXT = RGBColor(0xED, 0xEF, 0xEA)      # blanc cassé
MUTED = RGBColor(0x93, 0xA3, 0x9A)     # texte secondaire
LINE = RGBColor(0x2C, 0x47, 0x3C)      # filets / séparateurs

TITLE_FONT = "Georgia"
BODY_FONT = "Calibri"
MONO_FONT = "Consolas"

# Marges et repères de mise en page
LM = 0.9                                # marge gauche (pouces)
CONTENT_W = 11.55

HERE = Path(__file__).resolve().parent
OUT_PPTX = HERE / "Presentation_Blackjack_IA.pptx"
OUT_NOTES = HERE / "Notes_presentateur.md"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# Notes de présentateur collectées dans l'ordre de création des diapos —
# écrites dans un fichier .md séparé, volontairement PAS dans le .pptx.
SPEAKER_NOTES: list[tuple[str, dict]] = []


# --- Briques de bas niveau ----------------------------------------------
def _blank(prs: Presentation):
    """Diapo vierge (layout 6) au fond foncé."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG
    return slide


def _box(slide, left, top, width, height, wrap=True):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = wrap
    return tf


def _run(paragraph, text, size, color=TEXT, *, bold=False, italic=False, font=BODY_FONT, track=0.0):
    run = paragraph.add_run()
    run.text = text
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.name = font
    f.color.rgb = color
    if track:  # espacement des lettres (effet « eyebrow » professionnel)
        f._rPr.set("spc", str(int(track * 100)))
    return run


def _rect(slide, left, top, width, height, color, line_color=None, line_w=0.0):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                   Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if line_color is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_w)
    shape.shadow.inherit = False
    return shape


def _header(slide, kicker, title):
    """Accent or + sur-titre discret + titre + filet séparateur."""
    _rect(slide, LM + 0.02, 0.52, 0.42, 0.045, GOLD)          # petit trait d'accent
    if kicker:
        ktf = _box(slide, LM, 0.60, CONTENT_W, 0.35)
        _run(ktf.paragraphs[0], kicker.upper(), 12, GOLD, bold=True, track=2.2)
    ttf = _box(slide, LM - 0.02, 0.93, CONTENT_W, 0.78)
    _run(ttf.paragraphs[0], title, 29, TEXT, bold=True, font=TITLE_FONT)
    _rect(slide, LM, 1.74, CONTENT_W, 0.018, LINE)            # filet sous l'en-tête


def _register(title, note):
    SPEAKER_NOTES.append((title, note or {}))


# --- Constructeurs de diapositives ---------------------------------------
def add_title_slide(prs, note=None):
    slide = _blank(prs)
    # sur-titre centré
    eb = _box(slide, 0.5, 1.85, 12.333, 0.5)
    pe = eb.paragraphs[0]
    pe.alignment = PP_ALIGN.CENTER
    _run(pe, "PROJET NFP106 · INTELLIGENCE ARTIFICIELLE LIBRE", 14, GOLD, bold=True, track=3.0)
    # titre
    tb = _box(slide, 0.5, 2.45, 12.333, 1.5)
    pt = tb.paragraphs[0]
    pt.alignment = PP_ALIGN.CENTER
    _run(pt, "Blackjack IA", 60, TEXT, bold=True, font=TITLE_FONT)
    pt2 = tb.add_paragraph()
    pt2.alignment = PP_ALIGN.CENTER
    _run(pt2, "Solveur par recherche exacte vs apprentissage par renforcement", 20, GOLD)
    # filet décoratif centré
    _rect(slide, (13.333 - 3.0) / 2, 4.35, 3.0, 0.02, LINE)
    # bloc auteur
    meta = _box(slide, 0.5, 4.7, 12.333, 1.7)
    for i, (txt, sz, col) in enumerate([
        ("Lilian Strub", 21, TEXT),
        ("CNAM · 2025-2026 — Encadrant : Adrien Escourrou", 15, MUTED),
    ]):
        p = meta.paragraphs[0] if i == 0 else meta.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(6)
        _run(p, txt, sz, col)
    # discret rappel « cartes » en bas
    sb = _box(slide, 0.5, 6.55, 12.333, 0.5)
    ps = sb.paragraphs[0]
    ps.alignment = PP_ALIGN.CENTER
    _run(ps, "♠   ♥   ♦   ♣", 16, LINE)
    _register("Page de titre", note)
    return slide


def add_bullets_slide(prs, kicker, title, bullets, note=None):
    """bullets : "texte" | ("texte", 1) sous-puce | ("texte", "tip") « En clair »."""
    slide = _blank(prs)
    _header(slide, kicker, title)
    tf = _box(slide, LM, 1.98, CONTENT_W, 4.85)
    for i, item in enumerate(bullets):
        text, kind = item if isinstance(item, tuple) else (item, 0)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.05
        if kind == "tip":
            p.space_after = Pt(7)
            _run(p, "       En clair — ", 15, GOLD, italic=True, bold=True)
            _run(p, text, 15, TEXT, italic=True)
        elif kind == 1:
            p.space_after = Pt(7)
            _run(p, "       ·  ", 17, MUTED)
            _run(p, text, 17, MUTED)
        else:
            p.space_after = Pt(11)
            _run(p, "—  ", 20, GOLD, bold=True)
            _run(p, text, 20, TEXT)
    _register(title, note)
    return slide


def add_mono_slide(prs, kicker, title, mono_text, note=None, caption=""):
    """Diapo « maquette » : panneau sombre encadré, texte monospace."""
    slide = _blank(prs)
    _header(slide, kicker, title)
    panel = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                   Inches(LM), Inches(1.98), Inches(CONTENT_W), Inches(4.35))
    panel.fill.solid()
    panel.fill.fore_color.rgb = PANEL
    panel.line.color.rgb = LINE
    panel.line.width = Pt(1.0)
    panel.shadow.inherit = False
    tf = panel.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.35)
    tf.margin_top = Inches(0.2)
    for i, line in enumerate(mono_text.splitlines()):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.0
        _run(p, line if line else " ", 13.5, TEXT, font=MONO_FONT)
    if caption:
        ctf = _box(slide, LM, 6.42, CONTENT_W, 0.5)
        _run(ctf.paragraphs[0], caption, 13, MUTED, italic=True)
    _register(title, note)
    return slide


def add_layers_slide(prs, kicker, title, layers, note=None, footnote=""):
    """Diagramme d'architecture en couches (rectangles empilés)."""
    slide = _blank(prs)
    _header(slide, kicker, title)
    top, height, gap, left, width = 2.05, 0.86, 0.16, 2.2, 8.9
    for i, (name, desc) in enumerate(layers):
        y = top + i * (height + gap)
        rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                      Inches(left), Inches(y), Inches(width), Inches(height))
        rect.fill.solid()
        rect.fill.fore_color.rgb = PANEL
        rect.line.color.rgb = GOLD
        rect.line.width = Pt(1.0)
        rect.shadow.inherit = False
        tf = rect.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        _run(p, name + "   ", 18, GOLD, bold=True, font=MONO_FONT)
        _run(p, "— " + desc, 13.5, TEXT)
    arrow = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(1.15), Inches(top),
                                   Inches(0.55), Inches(len(layers) * (height + gap) - gap))
    arrow.fill.solid()
    arrow.fill.fore_color.rgb = LINE
    arrow.line.fill.background()
    arrow.shadow.inherit = False
    _run(arrow.text_frame.paragraphs[0], "dépend de", 9, TEXT, bold=True)
    if footnote:
        ftf = _box(slide, LM, 6.5, CONTENT_W, 0.5)
        _run(ftf.paragraphs[0], footnote, 13, MUTED, italic=True)
    _register(title, note)
    return slide


def add_questions_slide(prs, note=None):
    slide = _blank(prs)
    tb = _box(slide, 0.5, 2.7, 12.333, 1.4)
    p = tb.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    _run(p, "Questions", 54, TEXT, bold=True, font=TITLE_FONT)
    _rect(slide, (13.333 - 3.0) / 2, 4.05, 3.0, 0.02, LINE)
    sub = _box(slide, 0.5, 4.25, 12.333, 1.2)
    ps = sub.paragraphs[0]
    ps.alignment = PP_ALIGN.CENTER
    _run(ps, "Merci de votre attention", 20, GOLD)
    ps2 = sub.add_paragraph()
    ps2.alignment = PP_ALIGN.CENTER
    _run(ps2, "Lilian Strub · Blackjack IA · NFP106 — CNAM", 14, MUTED, italic=True)
    _register("Questions", note)
    return slide


def _add_footers(prs):
    """Filet + pied de page (nom à gauche, numéro à droite) sur toutes les
    diapos sauf la page de titre."""
    total = len(prs.slides)
    for idx, slide in enumerate(prs.slides, start=1):
        if idx == 1:
            continue
        _rect(slide, LM, 7.02, CONTENT_W, 0.014, LINE)
        ltf = _box(slide, LM, 7.08, 8.0, 0.35)
        _run(ltf.paragraphs[0], "Blackjack IA · Lilian Strub", 9, MUTED)
        rtf = _box(slide, 10.4, 7.08, 2.03, 0.35)
        pr = rtf.paragraphs[0]
        pr.alignment = PP_ALIGN.RIGHT
        _run(pr, f"{idx} / {total}", 9, MUTED)


# --- Maquettes (écrans réels de la CLI) ----------------------------------
# Les trois maquettes ci-dessous reprennent des sorties RÉELLEMENT PRODUITES
# par `python -m blackjack_ia` (menu, panneau du solveur, tableau de
# comparaison à 80 000 mains — voir README § Exemples d'utilisation et
# docs/documentation.md § 6) plutôt que des chiffres inventés.
MENU_MOCKUP = r"""
   ██████╗ ██╗      █████╗  ██████╗██╗  ██╗     ██╗ █████╗
   ██╔══██╗██║     ██╔══██╗██╔════╝██║ ██╔╝     ██║██╔══██╗
   ██████╔╝██║     ███████║██║     █████╔╝      ██║███████║
   ██╔══██╗██║     ██╔══██║██║     ██╔═██╗  ██   ██║██╔══██║
   ██████╔╝███████╗██║  ██║╚██████╗██║  ██╗ ╚█████╔╝██║  ██║
   ╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝  ╚════╝ ╚═╝  ╚═╝

   Projet NFP106 -- Intelligence Artificielle Libre (CNAM)

   1. Regarder un agent jouer
   2. Comparer les agents (simulation)
   3. Entraîner l'agent par renforcement (Q-learning)
   4. Interroger le solveur (EV d'une main)
   5. Quitter

   Choix ▸ _
"""

SOLVER_MOCKUP = r"""
   Entrez les deux cartes du joueur puis la carte visible du croupier.

   ╭───────── Solveur — détail de la décision ──────────╮
   │ Main : 10♠ 6♥  (16)   Carte visible croupier : 10♣ │
   │                                                     │
   │ -> Abandonner   EV = -0.5000                        │
   │    Tirer        EV = -0.5398                        │
   │    Rester       EV = -0.5404                        │
   │    Doubler      EV = -1.0797                        │
   │                                                     │
   │ Action recommandée : Abandonner                      │
   ╰─────────────────────────────────────────────────────╯
"""

COMPARE_MOCKUP = r"""
   Comparaison des agents — 80 000 mains simulées par agent

   ┌──────────────────────────────┬────────┬──────────┬──────────┐
   │ Agent                        │ Win %  │ EV / mise│ Accord   │
   ├──────────────────────────────┼────────┼──────────┼──────────┤
   │ Solveur (recherche exacte)   │ 42.7 % │  -0.24 % │    —     │
   │ Stratégie de base (livre)    │ 42.6 % │  -0.39 % │  99.9 %  │
   │ Agent Q-learning (3M épis.)  │ 42.6 % │  -1.14 % │  92.6 %  │
   │ Aléatoire (ligne de base)    │ 25.2 % │ -33.20 % │  27.6 %  │
   └──────────────────────────────┴────────┴──────────┴──────────┘
"""


# --- Assemblage du diaporama ---------------------------------------------
def build():
    SPEAKER_NOTES.clear()
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    # 1 — Titre
    add_title_slide(prs, {
        "duree": "~20 s",
        "but": "Se présenter, annoncer le sujet en une phrase, donner le plan + la durée.",
        "dire": [
            "« Bonjour, je m'appelle Lilian Strub, je présente mon projet du module "
            "NFP106, Intelligence Artificielle Libre. »",
            "« Le projet : deux agents IA qui apprennent à jouer au Blackjack par deux "
            "voies complètement différentes — un solveur qui calcule, un agent qui "
            "apprend — et que je compare objectivement entre eux. »",
            "Annoncer le plan et la durée (20-25 min + questions).",
        ],
    })

    # 2 — Plan
    add_bullets_slide(
        prs, "Plan", "Au programme",
        [
            "Pourquoi ce projet : contexte, objectif, provenance du moteur de jeu",
            "Démonstration en direct (≈ 5 min)",
            "Architecture, choix techniques, et les deux agents IA pas à pas",
            "Un bug réel trouvé en testant, et comment il a été corrigé",
            "Validation, métriques, limites",
            "Bilan, usage de l'IA générative, questions",
        ],
        {
            "duree": "~20 s",
            "but": "Donner un fil conducteur clair dès le départ.",
            "dire": ["Lire le plan rapidement, sans s'y attarder — il sert de repère pour le jury."],
        })

    # 3 — Contexte
    add_bullets_slide(
        prs, "Contexte", "Pourquoi ce projet ?",
        [
            "Le Blackjack est un problème de décision sous incertitude bien documenté : "
            "la décision optimale est publiée dans la littérature (Thorp, Wong...).",
            ("Ça change tout pour un projet d'IA : je peux vérifier mes agents contre "
             "une référence externe, pas seulement les regarder jouer et espérer que "
             "c'est bon.", "tip"),
            "Le moteur de jeu (cartes, règles, déroulement d'une manche) est repris et "
            "adapté d'un projet fait dans un autre module (NFP01, POO, même CNAM).",
            ("Assumé sans détour : la contribution IA de CE projet, c'est le paquet "
             "ai/ — solveur + agent par renforcement — qui n'existait pas avant.", 1),
        ],
        {
            "duree": "~1.5 min",
            "but": "Justifier le choix du sujet et désamorcer la question de provenance avant qu'on la pose.",
            "dire": [
                "Le fait de pouvoir vérifier contre une référence publiée est la vraie "
                "raison du choix — insister là-dessus plutôt que sur « j'aime le Blackjack ».",
                "Dire la phrase de provenance calmement, sans se justifier à outrance : "
                "c'est un fait assumé, documenté dans le README, pas une faute cachée.",
            ],
            "questions": [
                ("Le moteur de jeu n'est-il pas juste recopié de ton autre projet ?",
                 "Oui pour l'infrastructure (assumé, voir README § Provenance), non pour "
                 "la contribution IA — ai/ est entièrement nouveau, dans une direction "
                 "différente du projet précédent (recherche/apprentissage plutôt que "
                 "comptage de cartes)."),
            ],
        })

    # 4 — Objectif
    add_bullets_slide(
        prs, "Objectif", "Deux façons radicalement différentes de jouer",
        [
            "Un solveur qui CALCULE la décision optimale par recherche exacte dans "
            "l'arbre des tirages futurs — aucune table fournie.",
            "Un agent qui APPREND une politique en jouant des millions de mains contre "
            "lui-même, sans jamais recevoir la solution.",
            "Les deux sont comparés entre eux et à deux références (stratégie publiée, "
            "agent aléatoire) sur le vrai moteur de jeu, avec de vraies métriques.",
            ("« Calculer » et « apprendre » sont les deux grandes familles de l'IA de "
             "décision vues en cours — ce projet les met côte à côte sur le même "
             "problème pour rendre la différence mesurable, pas juste théorique.", "tip"),
        ],
        {
            "duree": "~1.5 min",
            "but": "Présenter la thèse centrale du projet : comparer, pas juste construire.",
            "dire": [
                "Le mot clé est « comparer » : le projet ne se contente pas d'un agent "
                "qui joue, il mesure objectivement lequel est le meilleur et pourquoi.",
            ],
        })

    # 5 — Rappel express
    add_bullets_slide(
        prs, "Rappel express", "Le blackjack en 30 secondes",
        [
            "But : approcher 21 sans le dépasser, faire mieux que le croupier.",
            "À chaque tour : Tirer, Rester, Doubler, Séparer une paire, ou Abandonner.",
            "La difficulté : la bonne décision dépend de la main ET de la carte "
            "visible du croupier — des centaines de situations différentes.",
            ("C'est exactement ce qui rend le problème intéressant pour l'IA : une "
             "grille de décision publiée existe, mais personne ne voit, en la lisant, "
             "COMMENT elle a été obtenue.", "tip"),
        ],
        {
            "duree": "~45 s",
            "but": "S'assurer que tout le monde suit, sans s'attarder (le jury connaît probablement déjà le jeu).",
            "dire": ["Aller vite ici — un rappel, pas un cours de Blackjack."],
        })

    # 6 — Démarche
    add_bullets_slide(
        prs, "Démarche", "Comment le projet a été construit",
        [
            "1. Récupération et adaptation du moteur de jeu existant (simplifié : pas "
            "de comptage, pas d'assurance — pour se concentrer sur la nouveauté).",
            "2. Modélisation du Blackjack comme un problème de décision sous incertitude "
            "(état = total / soft / carte croupier) — le socle des deux agents.",
            "3. Construction du solveur : distribution du croupier, puis recherche "
            "récursive de l'action d'espérance maximale.",
            "4. Construction de l'agent Q-learning : MDP, boucle d'entraînement en "
            "auto-jeu, politique epsilon-greedy.",
            "5. Écriture des tests — qui a directement révélé un bug réel (§ plus loin).",
            "6. Harnais de comparaison, CLI, documentation.",
        ],
        {
            "duree": "~2 min",
            "but": "Montrer une vraie démarche d'ingénieur, dans l'ordre réel (voir aussi l'historique Git).",
            "dire": ["Ne pas lire chaque étape mot pour mot — donner le rythme, insister sur le fait que les tests sont venus AVANT la certitude que ça marchait, pas après."],
        })

    # 7 — Démo (plan)
    add_bullets_slide(
        prs, "Démonstration", "Démonstration en direct  (≈ 5 min max)",
        [
            "1. Interroger le solveur : une main connue (10, 6 contre 10) → le panneau "
            "d'espérances, et pourquoi Abandonner gagne ici.",
            "2. Regarder un agent jouer : 2-3 manches avec le solveur, commenter une "
            "décision en direct.",
            "3. Comparer les agents : lancer une simulation, montrer le tableau de "
            "métriques, pointer l'EV et le taux d'accord avec le solveur.",
            ("Filet de sécurité : si le direct plante ou traîne, les captures des "
             "diapos suivantes suffisent à continuer sans perdre de temps.", 1),
        ],
        {
            "duree": "~15 s (plan) + 5 min (démo)",
            "but": "Annoncer clairement ce qui va être montré pour que le jury suive facilement.",
            "montrer": "python -m blackjack_ia, dans un terminal déjà ouvert et prêt.",
            "dire": ["Énoncer le plan de démo avant de basculer sur le terminal — le jury sait alors à quoi s'attendre."],
        })

    # 8 — Démo mono : menu
    add_mono_slide(
        prs, "Démonstration", "Le menu principal",
        MENU_MOCKUP,
        caption="Quatre modes : regarder, comparer, entraîner, interroger — un agent par facette de la démonstration.",
        note={
            "duree": "inclus dans les 5 min de démo",
            "but": "Repère visuel si la démo en direct est interrompue.",
            "dire": ["Utiliser cette diapo seulement en filet de sécurité — sinon rester sur le terminal en direct."],
        })

    # 9 — Démo mono : solveur
    add_mono_slide(
        prs, "Démonstration", "Interroger le solveur : un résultat réel",
        SOLVER_MOCKUP,
        caption="Capture réelle (pas inventée) — menu 4, main 10♠6♥ contre 10 visible.",
        note={
            "duree": "inclus dans les 5 min de démo",
            "but": "Montrer que le solveur explique sa décision, pas seulement qu'il la donne.",
            "dire": [
                "Expliquer une phrase : Abandonner a l'EV la moins mauvaise (-0.50), donc "
                "c'est l'action recommandée — même si Tirer ou Rester semblent moins "
                "définitifs à l'instinct.",
            ],
        })

    # 10 — Démo mono : comparaison
    add_mono_slide(
        prs, "Démonstration", "Comparer les agents : un résultat chiffré",
        COMPARE_MOCKUP,
        caption="Chiffres réels du README (80 000 mains par agent, graine fixée pour la reproductibilité).",
        note={
            "duree": "inclus dans les 5 min de démo",
            "but": "Montrer la métrique la plus originale du projet : l'accord avec le solveur.",
            "dire": [
                "Le solveur sert de référence exacte : la stratégie de base publiée s'en "
                "approche à 99,9 %, l'agent Q-learning à 92,6 % — c'est ce qui explique "
                "l'écart d'EV entre les deux.",
            ],
            "questions": [
                ("Pourquoi l'agent par renforcement est-il moins bon que le solveur ?",
                 "Espace d'actions volontairement restreint (pas de Séparer/Abandonner "
                 "appris, délégués au solveur) et budget d'entraînement modeste (3M "
                 "épisodes) — des choix de portée assumés, pas des limitations subies."),
            ],
        })

    # 11 — Fonctionnalités
    add_bullets_slide(
        prs, "Fonctionnalités", "Ce que le projet sait faire",
        [
            "Solveur par recherche exacte (expectiminimax mémoïsé) — aucune table codée en dur.",
            "Agent Q-learning entraîné (3 millions d'épisodes livrés, ré-entraînable).",
            "Deux références de comparaison : stratégie de base publiée, agent aléatoire.",
            "Moteur de jeu complet : Tirer/Rester/Doubler/Séparer/Abandonner, sabot "
            "multi-jeux, règles paramétrables.",
            "CLI interactive à 4 modes + 2 scripts autonomes (entraînement, courbe "
            "d'apprentissage) + 91 tests automatisés.",
        ],
        {
            "duree": "~1 min",
            "but": "Lister sans détailler — le détail vient dans les diapos suivantes.",
            "dire": ["Aller vite, cette diapo est un sommaire des capacités, pas une explication."],
        })

    # 12 — Architecture
    add_layers_slide(
        prs, "Architecture", "Le code, rangé en étages",
        [
            ("ai/", "solveur + agent Q-learning — ne dépend QUE de core/"),
            ("core/", "cartes, main, sabot, règles — fondations sans dépendance"),
            ("strategies/", "adaptateurs Strategy (polymorphisme) vers le moteur de jeu"),
            ("game/ + evaluation.py + ui/", "moteur de jeu, harnais de comparaison, CLI"),
        ],
        note={
            "duree": "~1.5 min",
            "but": "Montrer une architecture pensée, pas empilée au hasard.",
            "dire": [
                "Point clé : ai/ ne dépend que de core/ — le solveur et l'agent sont "
                "testables et compréhensibles isolément, sans avoir besoin de comprendre "
                "tout le moteur de jeu autour.",
            ],
            "questions": [
                ("Pourquoi Rules est-il dans core/ et pas dans game/ ?",
                 "Pour éviter un cycle d'imports : ai/ a besoin de connaître certaines "
                 "règles (17 soft, double après split...) sans dépendre du moteur de jeu, "
                 "qui lui-même dépend des stratégies, qui dépendent de ai/."),
            ],
        },
        footnote="La flèche indique la direction de dépendance : le bas ne connaît jamais le haut.")

    # 13 — Le solveur, pas à pas
    add_bullets_slide(
        prs, "Le solveur", "Expectiminimax : calculer, pas deviner",
        [
            "Étage 1 — distribution du croupier : programmation dynamique mémoïsée "
            "(functools.lru_cache), même principe qu'un DFS/UCS qui n'explore jamais "
            "deux fois le même état.",
            "Étage 2 — recherche récursive : à chaque décision, on maximise sur les "
            "actions ; entre deux décisions, un nœud de hasard moyenne les 13 valeurs "
            "de carte possibles.",
            ("C'est l'extension directe de Minimax/Alpha-Beta (vu en TP02, jeu de Hex) "
             "à un problème sans adversaire : le croupier ne joue pas CONTRE le joueur, "
             "seul le hasard des tirages remplace l'adversaire — d'où « expecti- » "
             "(espérance) plutôt que « mini- » (minimum).", "tip"),
            "Résultat : l'espérance de gain exacte de chaque action, sous hypothèse de "
            "sabot infini — et l'action recommandée est celle d'espérance maximale.",
        ],
        {
            "duree": "~2 min",
            "but": "Montrer la maîtrise technique du solveur — probablement la diapo la plus questionnée.",
            "dire": [
                "Insister sur le lien avec Alpha-Beta/Hex du cours : ce n'est pas un "
                "algorithme choisi au hasard, c'est l'extension logique de ce qui a été vu en TP02.",
            ],
        })

    # 14 — L'agent Q-learning, pas à pas
    add_bullets_slide(
        prs, "L'agent Q-learning", "Apprendre par essais/erreurs",
        [
            "Le Blackjack est formalisé comme un MDP : état = (total, soft, carte "
            "croupier), actions = Tirer/Rester/Doubler, récompense à la fin de la main.",
            "Mise à jour Q-learning : Q(s,a) += alpha × (r + gamma × max Q(s',a') − Q(s,a)) "
            "— exactement l'algorithme vu en cours (CNAM_06, GridWorld), appliqué ici à "
            "un jeu de cartes plutôt qu'à une grille.",
            "Politique epsilon-greedy : on explore beaucoup au début (choix aléatoires), "
            "puis on exploite de plus en plus ce qu'on a appris.",
            ("Aucune table de stratégie fournie a priori : au départ l'agent ne sait "
             "littéralement rien jouer. Toute sa compétence émerge de 3 millions de "
             "mains simulées contre lui-même.", "tip"),
        ],
        {
            "duree": "~2 min",
            "but": "Montrer que l'algorithme du cours a été appliqué et compris, pas copié-collé.",
            "dire": [
                "Dire clairement : Séparer et Abandonner ne sont PAS appris (délégués au "
                "solveur) — un choix de portée assumé, pas oublié.",
            ],
        })

    # 15 — Choix techniques
    add_bullets_slide(
        prs, "Choix techniques", "Pourquoi deux agents plutôt qu'un",
        [
            "Comparer, pas seulement jouer : le solveur sert de référence EXACTE pour "
            "juger la qualité de ce que l'agent a appris (taux d'accord décision par "
            "décision) — une mesure qui n'existerait pas avec un seul agent.",
            "Patron Stratégie : une classe abstraite Strategy + 4 implémentations, "
            "toutes interchangeables sans modifier le moteur de jeu — polymorphisme direct.",
            ("_AgreementTracker (évaluation.py) : motif Décorateur — enveloppe une "
             "stratégie pour comparer chaque décision au solveur, sans la modifier ni "
             "modifier le moteur qui l'appelle. Même principe que le Traceur du TP02.", "tip"),
            "Dépendances minimales : rich + pyfiglet pour l'affichage seulement — tout "
            "le moteur et toute la couche IA reposent sur la bibliothèque standard.",
        ],
        {
            "duree": "~1.5 min",
            "but": "Montrer des décisions de conception réfléchies, pas prises par hasard.",
            "dire": ["Le Décorateur est un bon exemple à détailler si le jury pose une question sur les patrons de conception."],
        })

    # 16 — Point délicat : le bug
    add_bullets_slide(
        prs, "Point délicat", "Un bug réel, trouvé en écrivant les tests",
        [
            "En testant le solveur : il recommandait d'ABANDONNER un 17 dur contre un "
            "As (faux — 17 ne s'abandonne jamais), et de ne PAS séparer une paire de 8 "
            "contre un 10 (faux — « toujours séparer les 8 » est une règle connue).",
            ("Diagnostic : le calcul de la force du croupier ignorait un fait déjà connu "
             "au moment où le joueur décide — le croupier n'a PAS de Blackjack (sinon la "
             "manche se serait arrêtée avant). Le croupier était donc modélisé "
             "artificiellement plus fort qu'il ne l'est réellement.", "tip"),
            "Correction : exclure la carte cachée qui compléterait un Blackjack, "
            "renormaliser sur les 12 valeurs restantes.",
            "Effet mesuré : accord stratégie de base / solveur passé d'environ 95 % à "
            "99,9 % après correction — la validation la plus forte du projet.",
        ],
        {
            "duree": "~2.5 min",
            "but": "LE moment fort de la présentation — montrer une vraie démarche d'ingénieur, pas juste « ça marche ».",
            "dire": [
                "Raconter comme une histoire, avec le ton de la découverte : « en écrivant "
                "les tests, je suis tombé sur un résultat absurde... »",
                "Terminer sur le chiffre 99,9 % : deux méthodes indépendantes (un livre, "
                "une recherche qui part de zéro) qui n'ont RIEN en commun au départ et "
                "qui s'accordent presque parfaitement une fois le bug corrigé.",
            ],
            "questions": [
                ("Comment sais-tu que ton solveur est correct maintenant ?",
                 "Ce test précis sert désormais de non-régression (seuil 85 % d'accord). "
                 "Et une validation croisée indépendante : simulation Monte Carlo à 2M "
                 "tirages pour la distribution du croupier (écart max 0,09 point), et "
                 "300 000 mains rejouées sur le vrai moteur pour un cas limite (écart "
                 "entre les deux méthodes : 0,001)."),
            ],
        })

    # 17 — Validation & tests
    add_bullets_slide(
        prs, "Validation & tests", "91 tests + deux validations indépendantes",
        [
            "91 tests automatisés (unittest, stdlib) : primitives du jeu, modèle de "
            "transition, distribution du croupier, solveur, agent Q-learning, "
            "adaptateurs, moteur de jeu, harnais d'évaluation.",
            "Validation croisée indépendante n°1 : distribution du croupier vs "
            "simulation Monte Carlo à 2 millions de tirages — écart max 0,09 point.",
            "Validation croisée indépendante n°2 : « 11 dur contre 10 » rejoué 300 000 "
            "fois sur le vrai moteur (sabot fini) — écart de 0,001 avec le calcul "
            "interne du solveur (hypothèse de sabot infini).",
            ("Pourquoi deux validations indépendantes plutôt qu'une seule suite de "
             "tests : un test peut valider un code faux s'il a été écrit avec la même "
             "hypothèse erronée que le code — une méthode de calcul totalement "
             "différente ne peut pas reproduire la même erreur par coïncidence.", "tip"),
        ],
        {
            "duree": "~1.5 min",
            "but": "Montrer la rigueur de validation, au-delà des tests unitaires classiques.",
            "dire": ["Insister sur le POURQUOI de la double validation — c'est ce qui distingue une vérification sérieuse d'une suite de tests qui se contente de confirmer ses propres hypothèses."],
        })

    # 18 — Limites
    add_bullets_slide(
        prs, "Limites", "Limites assumées",
        [
            "Hypothèse de sabot infini pour le solveur et l'entraînement — standard "
            "pour une stratégie de base, mais ignore la composition réelle du sabot.",
            "SPLIT approximé : chaque main issue d'un split traitée indépendamment, "
            "sans modéliser la corrélation entre les deux mains.",
            "Agent Q-learning limité à Tirer/Rester/Doubler — Séparer/Abandonner "
            "délégués au solveur plutôt qu'appris.",
            "Pas d'assurance, pas de variante ENHC, pas de comptage de cartes — "
            "délibérément hors du champ (le comptage était la contribution du projet précédent).",
            "Interface uniquement CLI, pas de mode joueur humain interactif — le "
            "projet est centré sur la comparaison d'agents, pas sur le jeu par un humain.",
        ],
        {
            "duree": "~1.5 min",
            "but": "Montrer une conscience claire du périmètre — présenter 3-4 limites, pas toute la liste.",
            "dire": ["Choisir les limites à développer selon le temps restant plutôt que de toutes les lire."],
        })

    # 19 — Perspectives
    add_bullets_slide(
        prs, "Perspectives", "Pistes pour aller plus loin",
        [
            "Solveur composition-dependent, exact sur un sabot fini (au lieu de "
            "l'hypothèse de sabot infini).",
            "Modéliser SPLIT exactement (mains corrélées) plutôt que par approximation.",
            "Étendre l'espace d'actions appris du Q-learning à Séparer/Abandonner.",
            "Visualisation web de la courbe d'apprentissage et des arbres de décision.",
            "Adapter le solveur à un jeu de règles différent (ex. celles du projet "
            "NFP101, qui interdit l'abandon et restreint le double) pour une parité "
            "exacte si l'agent devait y être réintégré.",
        ],
        {
            "duree": "~1 min",
            "but": "Montrer que le projet a une suite pensée, pas juste « c'est fini, plus rien à ajouter ».",
            "dire": ["Rester bref — une piste développée vaut mieux que cinq citées sans explication."],
        })

    # 20 — Bilan
    add_bullets_slide(
        prs, "Bilan", "Ce que j'en retire — et l'entreprise",
        [
            "Comprendre par la pratique la différence entre « résoudre par recherche » "
            "et « résoudre par apprentissage » — pas seulement en théorie.",
            "L'importance de valider un résultat d'IA par un moyen INDÉPENDANT du code "
            "qui l'a produit — le bug du § précédent ne se serait jamais vu sans ça.",
            ("Transposable en entreprise : la même distinction — règle calculée "
             "explicitement vs modèle appris — se retrouve partout (un moteur de "
             "tarification calculé à la main vs un modèle de scoring appris). Savoir "
             "quand chaque approche est préférable (explicabilité, données "
             "disponibles, coût de calcul) est directement utile.", "tip"),
        ],
        {
            "duree": "~1.5 min",
            "but": "Répondre explicitement à « ce que ça vous a apporté » et « mis en œuvre en entreprise » (attendus du sujet).",
            "dire": ["Personnaliser avec ses propres mots plutôt que réciter — c'est la partie la plus personnelle de la présentation."],
        })

    # 21 — Usage de l'IA
    add_bullets_slide(
        prs, "Usage de l'IA", "Usage de l'IA générative — déclaré ouvertement",
        [
            "Outil : Claude (Anthropic), via Claude Code. Aucun autre.",
            "Ampleur : l'intégralité du code, des tests et de la documentation a été "
            "écrite avec l'IA, sous ma direction constante — chaque décision de "
            "conception a été prise explicitement, pas laissée à l'appréciation de l'IA seule.",
            "À quoi : conception de l'architecture, implémentation du solveur et de "
            "l'agent, débogage (dont le bug présenté plus haut), génération des 91 "
            "tests, rédaction de la documentation.",
            ("Ce que j'ai fait / validé : choix du sujet, lien explicite avec le cours, "
             "exécution effective de la suite de tests, des scripts d'entraînement et "
             "d'évaluation avec revue des résultats numériques, validation croisée "
             "indépendante du solveur. Capable d'expliquer chaque partie du code, y "
             "compris la formule de mise à jour du Q-learning et la récursion du solveur.", "tip"),
        ],
        {
            "duree": "~1.5 min",
            "but": "Répondre à l'exigence de déclaration explicite de l'IA (§3 du sujet) — être prêt à en discuter en détail.",
            "dire": [
                "Ton assumé, pas gêné : l'usage est déclaré, encadré, et je peux "
                "expliquer n'importe quelle ligne de code si on me le demande.",
            ],
            "questions": [
                ("Peux-tu expliquer telle partie du code sans l'IA ?",
                 "Oui — proposer spontanément d'expliquer la récursion du solveur ou la "
                 "formule de mise à jour du Q-learning au tableau si le jury le demande."),
            ],
        })

    # 22 — Références
    add_bullets_slide(
        prs, "Références", "Sources",
        [
            "Cours : CNAM_02 (recherche non informée/informée), CNAM_03 (recherche "
            "locale), CNAM_06 (MDP, Q-learning), TD01, TD02, TD03, TP02 (Hex) — Adrien "
            "Escourrou, NFP106.",
            "Sutton & Barto, Reinforcement Learning: An Introduction — Q-learning.",
            "Russell & Norvig, Artificial Intelligence: A Modern Approach — recherche, MDP.",
            "E. O. Thorp, Beat the Dealer ; S. Wong, Professional Blackjack — stratégie "
            "de Blackjack publiée (référence de comparaison du projet).",
            "IA générative : Claude (Anthropic), via Claude Code — voir README § Usage "
            "IA et docs/documentation.md § 7 pour le détail complet.",
        ],
        {
            "duree": "~30 s",
            "but": "Montrer les sources externes utilisées, au-delà du cours.",
            "dire": ["Lire rapidement, cette diapo sert surtout de référence si le jury demande une source précise."],
        })

    # 23 — Retour sur l'énoncé
    add_bullets_slide(
        prs, "Retour sur l'énoncé", "Ce que j'aurais changé (ou pas)",
        [
            "La liberté totale du sujet est un vrai atout — à garder telle quelle.",
            "Le délai de 6 mois est cohérent avec un vrai projet approfondi ; ce projet, "
            "développé en session compressée, montre que la contrainte de temps change "
            "surtout la manière de committer (par couche plutôt que par découverte "
            "progressive), pas la rigueur qu'on peut y mettre.",
            "Une clarification utile aurait été un exemple de barème détaillé pour la "
            "section « Si présence d'IA » (§4.5) — les critères sont qualitatifs, un "
            "exemple concret aiderait à calibrer l'effort de documentation.",
        ],
        {
            "duree": "~45 s",
            "but": "Répondre à un point explicitement attendu par le sujet (§5) — rester factuel, pas critique.",
            "dire": ["Ton constructif, pas revendicatif — c'est un retour d'expérience, pas une plainte."],
        })

    # 24 — Conclusion
    add_bullets_slide(
        prs, "Conclusion", "En résumé",
        [
            "Un projet FINI : deux agents IA fonctionnels, comparés objectivement, "
            "testés (91 tests), documentés.",
            "Deux voies radicalement différentes — calculer vs apprendre — mises côte "
            "à côte sur le même problème, avec des métriques qui les distinguent réellement.",
            "Un bug réel trouvé et corrigé méthodiquement, avec preuve de correction.",
            "Une comparaison objective et reproductible entre recherche exacte et "
            "apprentissage par renforcement — le cœur de la démonstration.",
        ],
        {
            "duree": "~30 s",
            "but": "Terminer sur une note claire et positive avant les questions.",
            "dire": ["Parler lentement ici — c'est la dernière chose que le jury retient avant les questions."],
        })

    # 25 — Questions
    add_questions_slide(prs, {
        "duree": "5 à 10 min",
        "but": "Échange avec le jury.",
        "dire": [
            "Rester silencieux et écouter la question en entier avant de répondre.",
            "Si une question touche un point déjà préparé (voir les « Si le jury "
            "demande » de chaque diapo), y répondre directement et concrètement.",
            "S'il ne reste plus de questions, remercier le jury et conclure sobrement.",
        ],
    })

    # 26 — Annexe (backup)
    add_mono_slide(
        prs, "Annexe", "Tableau de métriques complet (80 000 mains)",
        r"""
   Agent                          Mains   Win %  Push % BJ %  Buste % EV/mise  Accord
   Solveur (recherche exacte)    80 000   42.7%    --    --     --   -0.24%      --
   Stratégie de base (livre)     80 000   42.6%    --    --     --   -0.39%    99.9%
   Agent Q-learning (3M épis.)   80 000   42.6%    --    --     --   -1.14%    92.6%
   Aléatoire (ligne de base)     80 000   25.2%    --    --     --  -33.20%    27.6%
""",
        caption="Diapo de SECOURS — à n'afficher que si le jury demande le détail complet des colonnes.",
        note={
            "duree": "à n'afficher que si on te le demande",
            "but": "Diapo de secours pour les questions techniques sur les métriques.",
            "dire": ["Ne pas la présenter d'office — seulement si le jury demande le détail des colonnes push/blackjack/buste."],
        })

    _add_footers(prs)
    _attach_notes(prs)
    return prs


def _note_plaintext(note):
    """Rend une note en texte simple (pour le volet Notes du PowerPoint)."""
    lines = []
    if note.get("duree"):
        lines += [f"Durée indicative : {note['duree']}", ""]
    if note.get("but"):
        lines += [f"But de la diapo : {note['but']}", ""]
    if note.get("dire"):
        lines += ["Ce que tu peux dire :", ""]
        lines += list(note["dire"])
        lines += [""]
    if note.get("montrer"):
        lines += [f"À montrer / préparer : {note['montrer']}", ""]
    if note.get("astuce"):
        lines += [f"Astuce orale : {note['astuce']}", ""]
    if note.get("questions"):
        lines += ["Si le jury demande :", ""]
        lines += [f"« {q} »  →  {a}" for q, a in note["questions"]]
        lines += [""]
    return "\n".join(lines).strip()


def _attach_notes(prs):
    """Écrit les notes de présentateur dans le volet Notes de chaque diapo
    (même ordre que la création des diapos)."""
    for slide, (_title, note) in zip(prs.slides, SPEAKER_NOTES):
        slide.notes_slide.notes_text_frame.text = _note_plaintext(note)


def _render_note(num, title, note):
    """Met en forme une diapo dans le fichier de notes (Markdown)."""
    out = [f"## Diapo {num} — {title}", ""]
    if note.get("duree"):
        out += [f"*Durée indicative : {note['duree']}*", ""]
    if note.get("but"):
        out += [f"**But de la diapo :** {note['but']}", ""]
    if note.get("dire"):
        out += ["**Ce que tu peux dire :**", ""]
        out += [f"- {d}" for d in note["dire"]]
        out += [""]
    if note.get("montrer"):
        out += [f"**À montrer / préparer :** {note['montrer']}", ""]
    if note.get("astuce"):
        out += [f"**Astuce orale :** {note['astuce']}", ""]
    if note.get("questions"):
        out += ["**Si le jury demande :**", ""]
        out += [f"- *« {q} »* → {a}" for q, a in note["questions"]]
        out += [""]
    out += ["---", ""]
    return "\n".join(out)


def write_speaker_notes(path: Path):
    """Écrit le fichier de notes de présentateur (une section par diapo)."""
    head = [
        "# Notes de présentateur — Soutenance « Blackjack IA »",
        "",
        "> Fiche d'accompagnement du diaporama `Presentation_Blackjack_IA.pptx`.",
        "> **Une section par diapo, numérotée.** Les mêmes notes figurent aussi dans le",
        "> volet « Notes » de chaque diapo du PowerPoint (mode Présentateur). Ce fichier",
        "> reste pratique pour réviser ou le garder sous les yeux (téléphone, feuille, 2e écran).",
        "",
        "**Objectif global :** ~20 à 25 minutes, dont **5 min maximum de démo**, puis 5-10 min de questions.",
        "",
        "**Conseils généraux :**",
        "",
        "- Parle avec **tes mots** : ce sont des repères, pas un texte à réciter.",
        "- Regarde le **jury**, pas l'écran. Ralentis sur le bug (§16) et sur les deux agents (§13-14).",
        "- Chaque terme technique a déjà une explication « En clair » sur la diapo : appuie-toi dessus.",
        "- Surveille le temps : environ **1 minute par diapo** en moyenne (la démo et le bug sont les gros morceaux).",
        "- Tu n'es pas obligé de tout dire : si tu es en retard, garde l'essentiel (démo, architecture, bug, bilan).",
        "",
        "---",
        "",
    ]
    blocks = [_render_note(i, title, note) for i, (title, note) in enumerate(SPEAKER_NOTES, 1)]
    path.write_text("\n".join(head) + "\n".join(blocks), encoding="utf-8")


def main():
    prs = build()
    prs.save(str(OUT_PPTX))
    write_speaker_notes(OUT_NOTES)
    print(f"Diaporama généré : {OUT_PPTX}  ({len(prs.slides._sldIdLst)} diapositives)")
    print(f"Notes générées   : {OUT_NOTES}  ({len(SPEAKER_NOTES)} sections)")


if __name__ == "__main__":
    main()
