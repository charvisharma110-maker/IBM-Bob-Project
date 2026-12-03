# app.py - WORT QUEST: German vocabulary trainer (A2 / B1)
#
# Run with:  streamlit run app.py
#
# Features
#   - 70+ A2/B1 words with article (der/die/das), example sentence and category
#   - Flashcard mode and multiple-choice quiz mode
#   - German -> English or English -> German
#   - Filters: level, category, "only words I find hard", shuffle
#   - XP, levels, streak bonus, best streak, accuracy
#   - Progress and your own words are saved in JSON files
#   - Add / delete your own words, browse and search the whole word list
#   - Stats page: hardest words, mastered words, reset progress

import json
import os
import random

import streamlit as st

# ── 1. SETTINGS ──────────────────────────────────────────────────────────────
LEVELS = ["A2", "B1"]
CATEGORIES = [
    "Alltag",
    "Arbeit & Beruf",
    "Wohnen & Behörden",
    "Verben",
    "Adjektive & Wörter",
]
XP_PER_LEVEL = 100
TITLES = ["Newbie 🌱", "Explorer 🧭", "Word Hunter 🏹", "Language Pro 🎓", "Wort Master 👑"]
PRAISE = ["🎉 Great job!", "✨ Richtig!", "🚀 Super!", "💪 You got it!", "🌟 Sehr gut!"]
ENCOURAGE = ["💪 Keep going!", "📚 You'll get it next time!", "🌱 Practice makes perfect!"]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USER_FILE = os.path.join(BASE_DIR, "words.json")          # words added by the user
PROGRESS_FILE = os.path.join(BASE_DIR, "progress.json")   # XP and per-word results

# ── 2. STARTER WORDS (A2 / B1) ───────────────────────────────────────────────
# (article, german, english, level, category, example sentence, example in English)
_RAW_WORDS = [
    # --- Arbeit & Beruf ---
    ("die", "Erfahrung", "experience", "A2", "Arbeit & Beruf",
     "Ich habe schon Erfahrung im Verkauf.", "I already have experience in sales."),
    ("die", "Bewerbung", "job application", "A2", "Arbeit & Beruf",
     "Ich schicke morgen meine Bewerbung ab.", "I'm sending off my application tomorrow."),
    ("das", "Vorstellungsgespräch", "job interview", "B1", "Arbeit & Beruf",
     "Das Vorstellungsgespräch war sehr nett.", "The job interview was very nice."),
    ("der", "Lebenslauf", "CV / résumé", "A2", "Arbeit & Beruf",
     "Bitte schicken Sie Ihren Lebenslauf mit.", "Please send your CV along."),
    ("die", "Voraussetzung", "requirement / prerequisite", "B1", "Arbeit & Beruf",
     "Gute Deutschkenntnisse sind eine Voraussetzung.", "Good German skills are a requirement."),
    ("die", "Kenntnisse", "knowledge / skills (plural)", "B1", "Arbeit & Beruf",
     "Meine Computerkenntnisse sind gut.", "My computer skills are good."),
    ("die", "Aufgabe", "task", "A2", "Arbeit & Beruf",
     "Meine Aufgabe ist es, Regale aufzufüllen.", "My task is to restock shelves."),
    ("die", "Besprechung", "meeting", "B1", "Arbeit & Beruf",
     "Die Besprechung beginnt um zehn Uhr.", "The meeting starts at ten o'clock."),
    ("der", "Termin", "appointment", "A2", "Arbeit & Beruf",
     "Ich habe morgen einen Termin.", "I have an appointment tomorrow."),
    ("das", "Angebot", "offer", "B1", "Arbeit & Beruf",
     "Das Angebot klingt sehr interessant.", "The offer sounds very interesting."),
    ("der", "Arbeitgeber", "employer", "B1", "Arbeit & Beruf",
     "Mein Arbeitgeber ist sehr flexibel.", "My employer is very flexible."),
    ("die", "Schicht", "shift (at work)", "B1", "Arbeit & Beruf",
     "Meine Schicht beginnt um sechs Uhr.", "My shift starts at six o'clock."),

    # --- Wohnen & Behörden ---
    ("die", "Miete", "rent", "A2", "Wohnen & Behörden",
     "Die Miete ist zu hoch.", "The rent is too high."),
    ("die", "Kaution", "deposit", "B1", "Wohnen & Behörden",
     "Die Kaution beträgt zwei Monatsmieten.", "The deposit is two months' rent."),
    ("der", "Vertrag", "contract", "A2", "Wohnen & Behörden",
     "Ich muss den Vertrag noch unterschreiben.", "I still have to sign the contract."),
    ("die", "Rechnung", "bill / invoice", "A2", "Wohnen & Behörden",
     "Ich habe die Rechnung noch nicht bezahlt.", "I haven't paid the bill yet."),
    ("die", "Gebühr", "fee", "B1", "Wohnen & Behörden",
     "Für den Antrag zahlt man eine Gebühr.", "You pay a fee for the application."),
    ("der", "Antrag", "application (form)", "B1", "Wohnen & Behörden",
     "Ich habe den Antrag online ausgefüllt.", "I filled out the application online."),
    ("die", "Bescheinigung", "certificate / confirmation", "B1", "Wohnen & Behörden",
     "Ich brauche eine Bescheinigung von der Uni.", "I need a confirmation from the university."),
    ("die", "Anmeldung", "registration", "A2", "Wohnen & Behörden",
     "Die Anmeldung dauert nur fünf Minuten.", "The registration only takes five minutes."),
    ("die", "Unterkunft", "accommodation", "B1", "Wohnen & Behörden",
     "Wir suchen eine günstige Unterkunft.", "We are looking for cheap accommodation."),
    ("der", "Mitbewohner", "flatmate (male)", "A2", "Wohnen & Behörden",
     "Mein Mitbewohner kocht gern.", "My flatmate likes cooking."),
    ("die", "Nebenkosten", "additional costs (utilities)", "B1", "Wohnen & Behörden",
     "Die Nebenkosten sind in der Miete enthalten.", "The utilities are included in the rent."),
    ("die", "Zahlung", "payment", "B1", "Wohnen & Behörden",
     "Die Zahlung ist noch nicht angekommen.", "The payment has not arrived yet."),

    # --- Alltag ---
    ("die", "Entscheidung", "decision", "B1", "Alltag",
     "Das war keine leichte Entscheidung.", "That was not an easy decision."),
    ("die", "Möglichkeit", "possibility / option", "A2", "Alltag",
     "Es gibt mehrere Möglichkeiten.", "There are several options."),
    ("der", "Unterschied", "difference", "A2", "Alltag",
     "Was ist der Unterschied?", "What is the difference?"),
    ("das", "Ergebnis", "result", "B1", "Alltag",
     "Das Ergebnis kommt nächste Woche.", "The result comes next week."),
    ("die", "Meinung", "opinion", "A2", "Alltag",
     "Meiner Meinung nach ist das richtig.", "In my opinion that is right."),
    ("der", "Vorteil", "advantage", "B1", "Alltag",
     "Ein Vorteil ist, dass es nah ist.", "One advantage is that it is close."),
    ("der", "Nachteil", "disadvantage", "B1", "Alltag",
     "Der Nachteil ist der hohe Preis.", "The disadvantage is the high price."),
    ("die", "Nachricht", "message", "A2", "Alltag",
     "Ich habe dir eine Nachricht geschickt.", "I sent you a message."),
    ("die", "Einladung", "invitation", "A2", "Alltag",
     "Danke für die Einladung!", "Thanks for the invitation!"),
    ("die", "Verspätung", "delay", "B1", "Alltag",
     "Der Zug hat zehn Minuten Verspätung.", "The train is ten minutes late."),
    ("die", "Erkältung", "cold (illness)", "A2", "Alltag",
     "Ich habe eine Erkältung.", "I have a cold."),
    ("die", "Umgebung", "surroundings / area", "B1", "Alltag",
     "Die Umgebung ist ruhig und grün.", "The surroundings are quiet and green."),
    ("der", "Ausweis", "ID card", "A2", "Alltag",
     "Bitte zeigen Sie Ihren Ausweis.", "Please show your ID."),

    # --- Verben ---
    ("", "sich entscheiden", "to decide", "A2", "Verben",
     "Ich kann mich nicht entscheiden.", "I can't decide."),
    ("", "sich bewerben", "to apply (for a job)", "A2", "Verben",
     "Ich bewerbe mich bei einer Firma.", "I'm applying to a company."),
    ("", "vorschlagen", "to suggest", "B1", "Verben",
     "Ich schlage einen anderen Termin vor.", "I suggest a different appointment."),
    ("", "erledigen", "to get (something) done", "B1", "Verben",
     "Ich muss noch etwas erledigen.", "I still have to get something done."),
    ("", "vermissen", "to miss (someone)", "A2", "Verben",
     "Ich vermisse meine Familie.", "I miss my family."),
    ("", "sich beschweren", "to complain", "B1", "Verben",
     "Er beschwert sich über den Lärm.", "He is complaining about the noise."),
    ("", "ausfüllen", "to fill out", "A2", "Verben",
     "Bitte füllen Sie das Formular aus.", "Please fill out the form."),
    ("", "abgeben", "to hand in", "A2", "Verben",
     "Ich gebe die Arbeit morgen ab.", "I'm handing in the work tomorrow."),
    ("", "verbessern", "to improve", "B1", "Verben",
     "Ich möchte mein Deutsch verbessern.", "I want to improve my German."),
    ("", "empfehlen", "to recommend", "B1", "Verben",
     "Kannst du mir ein Restaurant empfehlen?", "Can you recommend a restaurant to me?"),
    ("", "verpassen", "to miss (a bus, an opportunity)", "B1", "Verben",
     "Ich habe den Bus verpasst.", "I missed the bus."),
    ("", "erreichen", "to reach / to get hold of", "B1", "Verben",
     "Wie kann ich Sie erreichen?", "How can I reach you?"),
    ("", "unterstützen", "to support", "B1", "Verben",
     "Meine Eltern unterstützen mich.", "My parents support me."),
    ("", "vergleichen", "to compare", "B1", "Verben",
     "Ich vergleiche die Preise.", "I'm comparing the prices."),
    ("", "sich erinnern", "to remember (an + Akk.)", "B1", "Verben",
     "Ich erinnere mich an den ersten Tag.", "I remember the first day."),
    ("", "sich gewöhnen", "to get used to (an + Akk.)", "B1", "Verben",
     "Ich gewöhne mich langsam an das Wetter.", "I'm slowly getting used to the weather."),
    ("", "sich entschuldigen", "to apologise", "A2", "Verben",
     "Ich möchte mich für die Verspätung entschuldigen.", "I want to apologise for being late."),
    ("", "verschieben", "to postpone / reschedule", "B1", "Verben",
     "Können wir den Termin verschieben?", "Can we reschedule the appointment?"),

    # --- Adjektive & Wörter ---
    ("", "zuverlässig", "reliable", "A2", "Adjektive & Wörter",
     "Sie ist sehr zuverlässig.", "She is very reliable."),
    ("", "pünktlich", "punctual / on time", "A2", "Adjektive & Wörter",
     "Bitte sei pünktlich!", "Please be on time!"),
    ("", "wahrscheinlich", "probably", "B1", "Adjektive & Wörter",
     "Ich komme wahrscheinlich später.", "I'll probably come later."),
    ("", "trotzdem", "nevertheless / still", "A2", "Adjektive & Wörter",
     "Es regnet, trotzdem gehe ich laufen.", "It's raining, but I'm going running anyway."),
    ("", "deshalb", "that's why / therefore", "A2", "Adjektive & Wörter",
     "Ich bin krank, deshalb bleibe ich zu Hause.", "I'm ill, that's why I'm staying at home."),
    ("", "außerdem", "besides / also", "A2", "Adjektive & Wörter",
     "Außerdem habe ich keine Zeit.", "Besides, I have no time."),
    ("", "obwohl", "although", "B1", "Adjektive & Wörter",
     "Ich gehe zur Arbeit, obwohl ich müde bin.", "I'm going to work although I'm tired."),
    ("", "während", "while / during", "B1", "Adjektive & Wörter",
     "Während ich koche, hört sie Musik.", "While I cook, she listens to music."),
    ("", "tatsächlich", "actually / indeed", "B1", "Adjektive & Wörter",
     "Das stimmt tatsächlich.", "That is actually true."),
    ("", "anstrengend", "tiring", "A2", "Adjektive & Wörter",
     "Die Arbeit ist anstrengend.", "The work is tiring."),
    ("", "selbstständig", "independent / self-employed", "B1", "Adjektive & Wörter",
     "Sie arbeitet selbstständig.", "She works self-employed."),
    ("", "gemütlich", "cosy", "A2", "Adjektive & Wörter",
     "Die Wohnung ist sehr gemütlich.", "The flat is very cosy."),
    ("", "günstig", "cheap / reasonably priced", "A2", "Adjektive & Wörter",
     "Das Zimmer ist günstig.", "The room is reasonably priced."),
    ("", "verfügbar", "available", "B1", "Adjektive & Wörter",
     "Das Zimmer ist ab Januar verfügbar.", "The room is available from January."),
    ("", "ziemlich", "quite / fairly", "A2", "Adjektive & Wörter",
     "Es ist ziemlich kalt heute.", "It's quite cold today."),
    ("", "eigentlich", "actually / really", "A2", "Adjektive & Wörter",
     "Eigentlich habe ich keine Zeit.", "Actually, I don't have time."),
    ("", "sogar", "even", "A2", "Adjektive & Wörter",
     "Er spricht sogar drei Sprachen.", "He even speaks three languages."),
    ("", "leider", "unfortunately", "A2", "Adjektive & Wörter",
     "Leider kann ich nicht kommen.", "Unfortunately I can't come."),
    ("", "bereits", "already", "B1", "Adjektive & Wörter",
     "Ich habe bereits bezahlt.", "I have already paid."),
]


def make_word(article, german, english, level, category, example="", example_en=""):
    """Build one word dictionary. 'key' is the unique id (article + word)."""
    return {
        "article": article,
        "german": german,
        "english": english,
        "level": level,
        "category": category,
        "example": example,
        "example_en": example_en,
        "key": f"{article} {german}".strip(),
    }


STARTER_WORDS = [make_word(*row) for row in _RAW_WORDS]


# ── 3. LOAD / SAVE HELPERS ───────────────────────────────────────────────────
def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default


def save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        pass  # saving is optional: the app keeps working without it


def clean_user_word(raw):
    """Turn a saved dictionary into a full word (also works for the old format)."""
    level = raw.get("level") if raw.get("level") in LEVELS else "A2"
    category = raw.get("category") if raw.get("category") in CATEGORIES else CATEGORIES[0]
    return make_word(
        raw.get("article", ""), raw.get("german", ""), raw.get("english", ""),
        level, category, raw.get("example", ""), raw.get("example_en", ""),
    )


def save_user_words():
    keep = ("article", "german", "english", "level", "category", "example", "example_en")
    save_json(USER_FILE, [{k: w[k] for k in keep} for w in st.session_state.user_words])


def save_progress():
    save_json(PROGRESS_FILE, st.session_state.progress)


# ── 4. SESSION STATE ─────────────────────────────────────────────────────────
def init_state():
    ss = st.session_state
    if "user_words" not in ss:
        raw = load_json(USER_FILE, [])
        ss.user_words = [
            clean_user_word(w) for w in raw
            if isinstance(w, dict) and w.get("german") and w.get("english")
        ]
    if "progress" not in ss:
        p = load_json(PROGRESS_FILE, {})
        stats = p.get("stats", {}) if isinstance(p, dict) else {}
        ss.progress = {
            "xp": int(p.get("xp", 0)) if isinstance(p, dict) else 0,
            "best_streak": int(p.get("best_streak", 0)) if isinstance(p, dict) else 0,
            "stats": stats if isinstance(stats, dict) else {},
        }
    defaults = {
        "index": 0, "show_answer": False, "streak": 0, "feedback": "",
        "seed": random.randint(0, 10**6),
        "quiz_key": None, "quiz_options": [], "quiz_answered": False,
        "quiz_choice": None, "quiz_right": 0, "quiz_total": 0,
    }
    for key, value in defaults.items():
        ss.setdefault(key, value)


# ── 5. WORD / DECK HELPERS ───────────────────────────────────────────────────
def all_words():
    return STARTER_WORDS + st.session_state.user_words


def find_word(key):
    return next((w for w in all_words() if w["key"] == key), None)


def is_weak(key):
    """A word is 'hard' if you got it wrong at least as often as right."""
    s = st.session_state.progress["stats"].get(key)
    if not s:
        return False
    wrong, right = s.get("wrong", 0), s.get("right", 0)
    return wrong > 0 and wrong >= right


def get_deck():
    """The cards that match the sidebar filters (optionally shuffled)."""
    ss = st.session_state
    levels = ss.get("f_levels", LEVELS)
    cats = ss.get("f_cats", CATEGORIES)
    deck = [w for w in all_words() if w["level"] in levels and w["category"] in cats]
    if ss.get("f_weak", False):
        deck = [w for w in deck if is_weak(w["key"])]
    if ss.get("f_shuffle", True):
        random.Random(ss.seed).shuffle(deck)
    return deck


def german_to_english():
    return st.session_state.get("direction", "German → English").startswith("German")


ARTICLE_COLOURS = {"der": "blue", "die": "red", "das": "green"}


def de_plain(w):
    return w["key"]


def de_md(w):
    """German word with a coloured article (Streamlit's built-in :colour[text])."""
    if w["article"]:
        return f":{ARTICLE_COLOURS[w['article']]}[**{w['article']}**] {w['german']}"
    return w["german"]


def front_md(w):
    return de_md(w) if german_to_english() else w["english"]


def back_md(w):
    return w["english"] if german_to_english() else de_md(w)


def back_plain(w):
    return w["english"] if german_to_english() else de_plain(w)


def totals():
    stats = st.session_state.progress["stats"].values()
    right = sum(s.get("right", 0) for s in stats)
    wrong = sum(s.get("wrong", 0) for s in stats)
    return right, wrong


# ── 6. SCORING AND NAVIGATION CALLBACKS ──────────────────────────────────────
def record(key, correct):
    """Save one result: XP, streak (with bonus after 3 in a row), per-word stats."""
    ss = st.session_state
    P = ss.progress
    s = P["stats"].setdefault(key, {"right": 0, "wrong": 0})
    if correct:
        s["right"] = s.get("right", 0) + 1
        bonus = 5 if ss.streak >= 3 else 0
        P["xp"] += 10 + bonus
        ss.streak += 1
        P["best_streak"] = max(P["best_streak"], ss.streak)
    else:
        s["wrong"] = s.get("wrong", 0) + 1
        ss.streak = 0
    save_progress()


def move(step, keep_feedback=False):
    ss = st.session_state
    deck = get_deck()
    if deck:
        ss.index = (ss.index + step) % len(deck)
    ss.show_answer = False
    if not keep_feedback:
        ss.feedback = ""


def reveal_answer():
    st.session_state.show_answer = True


def answer_card(correct):
    ss = st.session_state
    deck = get_deck()
    if not deck:
        return
    word = deck[ss.index % len(deck)]
    record(word["key"], correct)
    if correct:
        ss.feedback = random.choice(PRAISE)
        if ss.streak >= 3:
            ss.feedback += f"  🔥 {ss.streak} in a row! (+5 bonus XP)"
    else:
        ss.feedback = random.choice(ENCOURAGE)
    move(1, keep_feedback=True)


def reshuffle():
    st.session_state.seed = random.randint(0, 10**6)
    st.session_state.index = 0
    st.session_state.show_answer = False


def new_question():
    """Pick a quiz word (hard words are chosen more often) and 3 wrong options."""
    ss = st.session_state
    ss.quiz_answered = False
    ss.quiz_choice = None
    deck = get_deck()
    if not deck:
        ss.quiz_key = None
        return
    weak = [w for w in deck if is_weak(w["key"])]
    pool = weak if weak and random.random() < 0.5 else deck
    word = random.choice(pool)
    others = [w for w in all_words() if w["key"] != word["key"]]
    options = [word] + random.sample(others, min(3, len(others)))
    random.shuffle(options)
    ss.quiz_key = word["key"]
    ss.quiz_options = [w["key"] for w in options]


def answer_quiz(choice_key):
    ss = st.session_state
    ss.quiz_choice = choice_key
    ss.quiz_answered = True
    correct = choice_key == ss.quiz_key
    ss.quiz_total += 1
    if correct:
        ss.quiz_right += 1
    record(ss.quiz_key, correct)


def delete_user_word(key):
    st.session_state.user_words = [w for w in st.session_state.user_words if w["key"] != key]
    save_user_words()


def reset_progress():
    ss = st.session_state
    ss.progress = {"xp": 0, "best_streak": 0, "stats": {}}
    ss.streak = 0
    ss.quiz_right = 0
    ss.quiz_total = 0
    ss.confirm_reset = False
    save_progress()


# ── 7. PAGE SETUP ────────────────────────────────────────────────────────────
st.set_page_config(page_title="Wort Quest", page_icon="🎮", layout="centered")

# ── 8. START ─────────────────────────────────────────────────────────────────
init_state()
ss = st.session_state

# ── 9. SIDEBAR: FILTERS AND SETTINGS ─────────────────────────────────────────
st.sidebar.header("⚙️ Settings")
st.sidebar.radio("Direction", ["German → English", "English → German"], key="direction")
st.sidebar.multiselect("Level", LEVELS, default=LEVELS, key="f_levels")
st.sidebar.multiselect("Category", CATEGORIES, default=CATEGORIES, key="f_cats")
st.sidebar.checkbox("Only words I find hard", key="f_weak")
st.sidebar.checkbox("Shuffle cards", value=True, key="f_shuffle")
st.sidebar.button("🔀 Reshuffle", on_click=reshuffle, use_container_width=True)
st.sidebar.caption(f"{len(all_words())} words in total · {len(get_deck())} match your filters")

# ── 10. HEADER AND SCOREBOARD ────────────────────────────────────────────────
st.title("🎮 Wort Quest")
st.caption("German vocabulary trainer · A2 / B1")

P = ss.progress
right_total, wrong_total = totals()
answered = right_total + wrong_total
accuracy = int(100 * right_total / answered) if answered else 0
player_level = P["xp"] // XP_PER_LEVEL + 1
xp_in_level = P["xp"] % XP_PER_LEVEL
title = TITLES[min(player_level - 1, len(TITLES) - 1)]

m1, m2, m3, m4 = st.columns(4)
m1.metric("🏆 Level", player_level)
m2.metric("⚡ XP", P["xp"])
m3.metric(f"🔥 Streak (best {P['best_streak']})", ss.streak)
m4.metric("🎯 Accuracy", f"{accuracy}%")
st.progress(xp_in_level / XP_PER_LEVEL, text=f"{title} · {xp_in_level} / {XP_PER_LEVEL} XP to next level")

tab_cards, tab_quiz, tab_words, tab_stats = st.tabs(
    ["🃏 Flashcards", "🧠 Quiz", "📖 Words", "📊 Stats"]
)


# ── 11. TAB: FLASHCARDS ──────────────────────────────────────────────────────
def render_flashcards():
    deck = get_deck()
    if not deck:
        st.info("No cards match your filters. Change them in the sidebar.")
        return

    idx = ss.index % len(deck)
    w = deck[idx]

    st.progress((idx + 1) / len(deck), text=f"Card {idx + 1} / {len(deck)}")

    with st.container(border=True):
        hard = " · ⚠ needs practice" if is_weak(w["key"]) else ""
        st.caption(f"{w['level']} · {w['category']}{hard}")
        st.markdown(f"# {front_md(w)}")
        if ss.show_answer:
            st.markdown(f"### {back_md(w)}")
            if w["example"]:
                st.markdown(f"*„{w['example']}“*")
                if w["example_en"]:
                    st.caption(w["example_en"])
        else:
            st.caption("Tap “Show Answer” to see the meaning.")

    if ss.feedback:
        st.markdown(f"**{ss.feedback}**")

    b1, b2, b3 = st.columns([2, 1, 1])
    b1.button("👁 Show Answer", on_click=reveal_answer, use_container_width=True)
    b2.button("⬅ Prev", on_click=move, args=(-1,), use_container_width=True)
    b3.button("Next ➡", on_click=move, args=(1,), use_container_width=True)

    # Only after the answer is visible, so you cannot blind-guess
    if ss.show_answer:
        k, u = st.columns(2)
        k.button("✅ I Knew It!", key="knew", type="primary",
                 on_click=answer_card, args=(True,), use_container_width=True)
        u.button("❌ I Didn't Know It", key="didnt",
                 on_click=answer_card, args=(False,), use_container_width=True)


with tab_cards:
    render_flashcards()


# ── 12. TAB: QUIZ ────────────────────────────────────────────────────────────
def render_quiz():
    deck = get_deck()
    if not deck:
        st.info("No words match your filters. Change them in the sidebar.")
        return

    # Make a new question at the start, or if the old word was deleted
    word = find_word(ss.quiz_key) if ss.quiz_key else None
    if word is None or any(find_word(k) is None for k in ss.quiz_options):
        new_question()
        word = find_word(ss.quiz_key)

    prompt = "What does this mean?" if german_to_english() else "How do you say this in German?"
    with st.container(border=True):
        st.caption(f"{word['level']} · {word['category']} — {prompt}")
        st.markdown(f"# {front_md(word)}")

    for i, key in enumerate(ss.quiz_options):
        option = find_word(key)
        st.button(
            back_plain(option), key=f"opt_{i}", on_click=answer_quiz, args=(key,),
            disabled=ss.quiz_answered, use_container_width=True,
        )

    if ss.quiz_answered:
        if ss.quiz_choice == ss.quiz_key:
            st.success("✅ Richtig! +10 XP")
        else:
            st.error(f"❌ Not quite. The answer is: **{back_plain(word)}**")
        if word["example"]:
            st.caption(f"„{word['example']}“ — {word['example_en']}")
        st.button("Next question ➡", on_click=new_question, use_container_width=True)

    if ss.quiz_total:
        st.caption(f"This session: {ss.quiz_right} / {ss.quiz_total} correct")


with tab_quiz:
    render_quiz()


# ── 13. TAB: WORDS (add, delete, browse) ─────────────────────────────────────
with tab_words:
    with st.expander("➕  Add a new word"):
        with st.form("add_word_form", clear_on_submit=True):
            new_article = st.selectbox(
                "Article", ["", "der", "die", "das"],
                format_func=lambda a: a if a else "— none (verb / adjective)",
            )
            new_german = st.text_input("German word", placeholder="e.g. Termin")
            new_english = st.text_input("English meaning", placeholder="e.g. appointment")
            c1, c2 = st.columns(2)
            new_level = c1.selectbox("Level", LEVELS)
            new_cat = c2.selectbox("Category", CATEGORIES)
            new_example = st.text_input("Example sentence (optional)")
            new_example_en = st.text_input("Example in English (optional)")
            submitted = st.form_submit_button("Add word ✚")

            if submitted:
                if not new_german.strip() or not new_english.strip():
                    st.error("Please fill in both the German word and the English meaning.")
                else:
                    entry = make_word(
                        new_article, new_german.strip(), new_english.strip(),
                        new_level, new_cat, new_example.strip(), new_example_en.strip(),
                    )
                    if find_word(entry["key"]):
                        st.error(f"“{entry['key']}” is already in the list.")
                    else:
                        ss.user_words.append(entry)
                        save_user_words()
                        st.success(f"Added: **{entry['key']}** → {entry['english']}")

    if ss.user_words:
        st.subheader("Your words")
        for w in ss.user_words:
            left, right_col = st.columns([6, 1])
            left.markdown(f"**{w['key']}** → {w['english']} · {w['level']} · {w['category']}")
            right_col.button("🗑", key=f"del_{w['key']}", on_click=delete_user_word, args=(w["key"],))

    st.subheader("All words")
    search = st.text_input("Search", placeholder="German or English…", key="search_words").strip().lower()
    rows = [
        {"Article": w["article"], "German": w["german"], "English": w["english"],
         "Level": w["level"], "Category": w["category"]}
        for w in all_words()
        if not search or search in w["german"].lower() or search in w["english"].lower()
    ]
    st.dataframe(rows, use_container_width=True, hide_index=True)


# ── 14. TAB: STATS ───────────────────────────────────────────────────────────
with tab_stats:
    stats = P["stats"]
    mastered = [
        k for k, s in stats.items()
        if s.get("right", 0) >= 3 and s.get("right", 0) > 2 * s.get("wrong", 0)
    ]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Level", player_level)
    c2.metric("Total XP", P["xp"])
    c3.metric("Best streak", P["best_streak"])
    c4.metric("Words mastered", f"{len(mastered)} / {len(all_words())}")

    st.write(f"**Answers:** {right_total} right · {wrong_total} wrong · {accuracy}% accuracy")
    st.caption(f"Next level in {XP_PER_LEVEL - xp_in_level} XP")

    st.subheader("Words to practise")
    hardest = sorted(
        ((k, s) for k, s in stats.items() if s.get("wrong", 0) > 0 and find_word(k)),
        key=lambda item: item[1].get("wrong", 0), reverse=True,
    )[:5]
    if hardest:
        for k, s in hardest:
            w = find_word(k)
            st.write(f"• **{w['key']}** ({w['english']}) — {s.get('wrong', 0)} wrong, {s.get('right', 0)} right")
        st.caption("Tick “Only words I find hard” in the sidebar to practise these.")
    else:
        st.write("Nothing yet. Answer some cards and your hard words will show up here.")

    st.subheader("Reset")
    st.checkbox("Yes, I really want to delete my progress", key="confirm_reset")
    st.button("🗑 Reset progress", on_click=reset_progress, disabled=not ss.get("confirm_reset", False))