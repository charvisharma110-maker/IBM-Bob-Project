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
├── app.py            ← the whole application 
├── requirements.txt  ← pip dependency: streamlit
├── EXPLANATION.md    ← this file
├── words.json        ← auto-created when you add your first custom word
└── progress.json     ← auto-created when you answer your first card
```

Streamlit re-runs `app.py` from top to bottom every time the user clicks a button or
submits a form. Ordinary Python variables would reset on each re-run, so anything that
must survive (XP, streak, card index, word list, quiz state) is stored in
`st.session_state`.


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
