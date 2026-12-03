# Wort Quest — Beginner's Guide

## What this app does

**Wort Quest** is a German vocabulary trainer built with Python and Streamlit.
It has two study modes — a **Flashcard** mode and a **Quiz** mode — covering 74 built-in
A2/B1 words. You can add your own words, filter by level and category, track XP and streaks,
and see a Stats page showing your hardest words and overall progress.

---

## Architecture

The entire app lives in a **single file** (`app.py`). There are no extra UI libraries and
no HTML files — just Python and Streamlit.

```
german-flashcards/
├── app.py            ← the whole application (~660 lines)
├── requirements.txt  ← pip dependency: streamlit
├── EXPLANATION.md    ← this file
├── words.json        ← auto-created when you add your first custom word
└── progress.json     ← auto-created when you answer your first card
```

Streamlit re-runs `app.py` from top to bottom every time the user clicks a button or
submits a form. Ordinary Python variables would reset on each re-run, so anything that
must survive (XP, streak, card index, word list, quiz state) is stored in
`st.session_state`.

---

## What each part of app.py does

| Section | Lines | What it does |
|---------|-------|--------------|
| **§1 — Settings** | 21–37 | Constants: `LEVELS`, `CATEGORIES`, `XP_PER_LEVEL`, `TITLES`, `PRAISE`, `ENCOURAGE`, file paths for `words.json` and `progress.json`. |
| **§2 — `_RAW_WORDS` / `make_word` / `STARTER_WORDS`** | 39–216 | 74 built-in A2/B1 words as 7-tuples `(article, german, english, level, category, example_de, example_en)`. `make_word()` converts each tuple into a dict and adds a computed `key` field. `STARTER_WORDS` is the final list. |
| **§3 — `load_json` / `save_json` / `clean_user_word` / `save_user_words` / `save_progress`** | 219–253 | Helpers to read and write `words.json` and `progress.json`. `clean_user_word` validates a saved word and fills in defaults. Both save functions silently ignore OS errors so the app keeps running even if writing fails. |
| **§4 — `init_state()`** | 255–279 | Called once per browser tab. Loads `words.json` into `ss.user_words` and `progress.json` into `ss.progress`, then sets all remaining session state keys to their defaults using `ss.setdefault()`. |
| **§5 — Word / deck helpers** | 282–347 | `all_words()` merges starter + user words. `find_word(key)` looks up a word by its key. `is_weak(key)` returns True if wrong ≥ right for that word. `get_deck()` applies sidebar filters and optional shuffle. `german_to_english()` reads the direction toggle. `de_md()` renders a word with a coloured article. `front_md()` / `back_md()` / `back_plain()` return the correct side depending on direction. `totals()` sums all right/wrong counts from progress. |
| **§6 — Scoring / navigation callbacks** | 350–446 | `record(key, correct)` updates XP (+10, +5 bonus after streak ≥ 3), streak, best streak, and per-word stats, then saves `progress.json`. `move(step)` advances or rewinds the card index and clears the answer. `reveal_answer()` sets `show_answer = True`. `answer_card(correct)` calls `record` + picks a praise/encourage message + calls `move`. `reshuffle()` randomises the deck. `new_question()` picks a quiz word (hard words biased 50%) and 3 distractors. `answer_quiz(key)` records a quiz answer. `delete_user_word(key)` removes a word and saves. `reset_progress()` zeroes all stats and saves. |
| **§7 — Page setup** | 449–450 | `st.set_page_config` — must be the first Streamlit call. Sets browser tab title and icon. |
| **§8 — Start** | 452–454 | Calls `init_state()` and aliases `st.session_state` as `ss` for brevity. |
| **§9 — Sidebar** | 456–464 | Direction radio, Level multiselect, Category multiselect, hard-words checkbox, shuffle checkbox, Reshuffle button, word count caption. All widget values are stored directly in session state via `key=` arguments. |
| **§10 — Header and scoreboard** | 466–487 | Title + caption. Computes `player_level`, `xp_in_level`, `accuracy` from `ss.progress`. Shows four `st.metric` columns (Level, XP, Streak, Accuracy) and a progress bar to the next level. Creates the four tabs. |
| **§11 — `render_flashcards()`** | 490–533 | Called inside `tab_cards`. Shows a progress bar for deck position, a bordered card with the front word (and answer + example when revealed), a feedback line, and three navigation buttons. After reveal: adds "I Knew It" and "I Didn't Know It" score buttons. |
| **§12 — `render_quiz()`** | 536–575 | Called inside `tab_quiz`. Calls `new_question()` if needed. Shows the question word in a bordered card, four option buttons (disabled after answering), a success/error result, the example sentence, and a "Next question" button. |
| **§13 — Words tab** | 578–625 | An `st.expander` containing the add-word form (article, German, English, Level, Category, two optional example fields). Below it: a "Your words" list with a 🗑 delete button per row, then a searchable `st.dataframe` of all words. |
| **§14 — Stats tab** | 628–659 | Four metrics (Level, Total XP, Best streak, Mastered count). Answers summary line. Top-5 hardest words. A guarded Reset section — the button is disabled until a confirmation checkbox is ticked. |

---

## Why `st.session_state` is needed

Every button click in Streamlit causes the entire script to re-run from line 1.
Without `st.session_state`, these values would reset to their defaults on every click:

| Key | Without session state | With session state |
|-----|----------------------|--------------------|
| `ss.progress` (XP, streak, stats) | Resets to 0 / empty | Accumulates across answers |
| `ss.index` | Resets to 0 | Stays at the current card |
| `ss.show_answer` | Always False | Stays True until next card |
| `ss.user_words` | Reloaded from disk each time | Stable in memory |
| `ss.feedback` | Blank on every re-run | Shows praise/encourage for one card |
| `ss.quiz_key / quiz_options` | Re-randomised on every click | Stable while answering |
| `ss.seed` | Re-randomised on every click | Stable shuffle until Reshuffle |

The pattern used to safely initialise once:

```python
ss.setdefault("index", 0)      # only sets if key is missing
ss.setdefault("feedback", "")
```

---

## Application workflow

```
App starts
  └─► init_state()
        load words.json  → ss.user_words
        load progress.json → ss.progress  (xp, best_streak, stats)
        set index / show_answer / streak / feedback / quiz state defaults

Sidebar filters update ss.f_levels, ss.f_cats, ss.f_weak, ss.f_shuffle

── FLASHCARD MODE ──────────────────────────────────────────────────────────
get_deck()  →  filter + shuffle → deck
Show: front_md(deck[index])   (German word OR English, depending on direction)
User clicks "Show Answer"
  → reveal_answer()  → ss.show_answer = True  → re-run
  → back_md(word) + example sentence appear
User clicks "✅ I Knew It!"
  → answer_card(True)
        record(key, True): xp += 10 (+ bonus), streak++, save progress.json
        ss.feedback = random PRAISE (+ streak message if ≥ 3)
        move(+1): index++, show_answer = False
User clicks "❌ I Didn't Know It"
  → answer_card(False)
        record(key, False): streak = 0, save progress.json
        ss.feedback = random ENCOURAGE
        move(+1): index++, show_answer = False

── QUIZ MODE ───────────────────────────────────────────────────────────────
new_question(): pick word (50% bias to hard words), sample 3 distractors
Show: front_md(word)  +  4 option buttons
User clicks an option
  → answer_quiz(key): record result, disable buttons
  → show success (green) or error (red) + example sentence
  → "Next question ➡" → new_question()

── WORDS TAB ───────────────────────────────────────────────────────────────
Add word form → make_word() → ss.user_words.append() → save_user_words()
🗑 button → delete_user_word(key) → save_user_words()
Search box → filters the st.dataframe live

── STATS TAB ───────────────────────────────────────────────────────────────
Reads ss.progress["stats"] → mastered count, hardest 5 words
Reset: requires checkbox → reset_progress() → zeroes progress, saves
```

---

## Article colour-coding

| Article | Colour | Rendered as |
|---------|--------|------------|
| `der` | 🔵 Blue | **der** Lebenslauf |
| `die` | 🔴 Red | **die** Miete |
| `das` | 🟢 Green | **das** Ergebnis |
| *(none)* | plain text | sich entscheiden |

This follows a widely used German learning convention to help you memorise grammatical gender.
The colouring uses Streamlit's built-in `:colour[**text**]` Markdown syntax, so no custom CSS
is needed.

---

## XP and levelling system

| Event | XP earned |
|-------|-----------|
| Correct answer (flashcard or quiz) | +10 XP |
| Streak bonus (streak ≥ 3 at time of answer) | +5 XP extra |
| Wrong answer | 0 XP; streak resets to 0 |
| Level up | every 100 XP |

Player titles in order: **Newbie 🌱 → Explorer 🧭 → Word Hunter 🏹 → Language Pro 🎓 → Wort Master 👑**

A word is flagged **⚠ needs practice** (and chosen more often in quiz) when:
`wrong > 0` AND `wrong >= right` — i.e. you've got it wrong at least as often as right.

A word is **mastered** when: `right >= 3` AND `right > 2 × wrong`.

---

## How to run the app

**Step 1 — Install dependencies (once only):**

```bash
pip install -r requirements.txt
```

**Step 2 — Start the app:**

```bash
streamlit run app.py
```

Streamlit prints a local URL (usually `http://localhost:8501`). Open it in your browser.
Press **Ctrl + C** in the terminal to stop.

The app auto-reloads whenever you save `app.py`. No restart needed during development.

---

## 10 Test steps

Follow these in order to verify that every feature works.

### Test 1 — App loads
1. Run `streamlit run app.py` and open `http://localhost:8501`.
2. Confirm the title "🎮 Wort Quest" and four metrics (Level, XP, Streak, Accuracy) are visible.
3. Confirm four tabs appear: 🃏 Flashcards · 🧠 Quiz · 📖 Words · 📊 Stats.
4. ✅ Pass: app loads and scoreboard is visible.

### Test 2 — Flashcard reveal
1. On the Flashcards tab, confirm a word appears with level and category shown.
2. Click **👁 Show Answer**.
3. Confirm the English meaning appears in bold and the example sentence shows below.
4. ✅ Pass: answer reveal works.

### Test 3 — Navigation
1. Click **Next ➡** — confirm the card advances and the answer is hidden.
2. Click **⬅ Prev** — confirm it returns to the previous card.
3. ✅ Pass: navigation works and answer hides on each card change.

### Test 4 — XP and streak
1. Click **Show Answer** then **✅ I Knew It!** three times in a row.
2. Confirm XP increases by 10 each time, streak increases, and after the 3rd: "+5 bonus XP" appears in the feedback.
3. ✅ Pass: XP and streak bonus work.

### Test 5 — Wrong answer resets streak
1. Click **Show Answer** then **❌ I Didn't Know It**.
2. Confirm the streak resets to 0 and an encourage message appears.
3. ✅ Pass: wrong answer handling works.

### Test 6 — Sidebar filters
1. In the sidebar, deselect **B1** from the Level filter.
2. Confirm the card count in the sidebar caption drops (A2 words only).
3. ✅ Pass: filters apply to the deck.

### Test 7 — Quiz mode
1. Click the **🧠 Quiz** tab.
2. Confirm a word appears with 4 answer buttons.
3. Click the correct option — confirm it turns green and XP increases.
4. Click **Next question ➡** — confirm a new question loads.
5. ✅ Pass: quiz mode works end-to-end.

### Test 8 — Add a custom word
1. Click the **📖 Words** tab, expand **➕ Add a new word**.
2. Fill in all fields and click **Add word ✚**.
3. Confirm the success message appears and the word is listed under "Your words".
4. ✅ Pass: custom word added.

### Test 9 — Delete a custom word
1. Click the 🗑 button next to a custom word.
2. Confirm it disappears from the list.
3. ✅ Pass: deletion works.

### Test 10 — Progress persists after restart
1. Answer several cards and add a custom word.
2. Stop the app (`Ctrl+C`) and restart with `streamlit run app.py`.
3. Confirm XP, best streak, and your custom word are still present.
4. ✅ Pass: `words.json` and `progress.json` persist correctly.

---

## Technical decisions

### Why Streamlit?

Streamlit lets you build a fully working browser app using **only Python** — no HTML,
no CSS, no JavaScript. For a vocabulary trainer the development speed and simplicity
outweigh any customisation limits. One `pip install` and one command is all it takes.

### Why `st.session_state`?

Streamlit's execution model is **stateless by default**: every interaction re-runs the
entire script. `st.session_state` is the framework's built-in mechanism for holding
values across those re-runs — the right tool for this job, with no extra libraries needed.

### Why two JSON files instead of one?

`words.json` stores only the user's custom vocabulary; `progress.json` stores only
XP/streak/per-word stats. Keeping them separate means you can delete your progress
without losing your custom words, and you can share your word list without sharing your
score data.

### Why `ss.setdefault()` instead of `if key not in ss`?

`ss.setdefault(key, value)` is a single line that reads "set this key only if it
doesn't exist yet". It is equivalent to `if key not in ss: ss.key = value` but more
concise. Used for all the simple scalar defaults in `init_state()`.

### Why `random.Random(ss.seed).shuffle(deck)` instead of `random.shuffle`?

Using a seeded `Random` instance means the shuffle is **stable** across re-runs as long
as `ss.seed` doesn't change. This prevents the deck from re-ordering on every button
click. The seed only changes when the user explicitly clicks **🔀 Reshuffle**.

### Why is `get_deck()` called multiple times per render?

`get_deck()` is a pure function (reads state, no side effects) so calling it multiple
times is safe. It is called in the sidebar caption, in `render_flashcards()`, in
`render_quiz()`, and inside callbacks. This avoids passing the deck as a parameter
through every function and keeps each section self-contained.

### Why are quiz option buttons disabled after answering (`disabled=ss.quiz_answered`)?

Once an answer is submitted, clicking another option would call `answer_quiz` again,
recording a second result for the same question. Disabling the buttons prevents
double-scoring without needing any extra guard logic.
