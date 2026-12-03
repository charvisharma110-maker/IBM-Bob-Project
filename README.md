# IBM-Bob-Project
## Wort Quest – German Vocabulary Trainer

Wort Quest is a German vocabulary learning application designed to help learners improve their German vocabulary through interactive flashcards, quizzes, and progress tracking.

The application provides an engaging and simple learning experience, focusing on A2/B1-level German vocabulary.

## Features

- **Flashcards:** Learn German vocabulary with interactive flashcards.
- **Quiz Mode:** Test your knowledge and practise vocabulary.
- **Vocabulary Filters:** Filter words to make learning more organised.
- **XP System:** Earn experience points (XP) as you practise.
- **Streak Tracking:** Keep track of your learning activity and consistency.
- **Own Words:** Add your own vocabulary to personalise your learning experience.
- **Progress Saving:** Save learning progress using JSON files.

## Technologies Used

- **Python** – Main programming language.
- **Streamlit** – Used to build the interactive web application.
- **JSON** – Used for storing vocabulary and user progress.

## Project Structure

```text
IBM-Bob-Project/
│
├── app.py              # Main Streamlit application
├── words.json          # German vocabulary data
├── progress.json       # User progress data
├── requirements.txt    # Project dependencies
├── EXPLANATION.md      # Project explanation
├── README.md           # Project documentation
└── .gitignore          # Files excluded from Git
```

## Installation and Setup

Follow these steps to run the application locally.

**1. Clone the repository**

```bash
git clone https://github.com/charvisharma110-maker/IBM-Bob-Project.git
```

**2. Navigate to the project folder**

```bash
cd IBM-Bob-Project
```

**3. Create a virtual environment**

```bash
python -m venv .venv
```

**4. Activate the virtual environment**

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

**5. Install the dependencies**

```bash
pip install -r requirements.txt
```

**6. Run the application**

```bash
streamlit run app.py
```

The application will open in your browser.

## How IBM Bob Helped Me

IBM Bob was used as an AI assistant throughout the development process. It helped with planning, code generation, understanding Streamlit and JSON functionality, and identifying and fixing errors.

I made the decisions about the application's features, ran the application, tested it manually, and checked that the documentation matched the code.

## Project Purpose

The main purpose of Wort Quest is to make German vocabulary learning more interactive, organised, and enjoyable. By combining flashcards, quizzes, and progress tracking, the application encourages learners to practise regularly and improve their vocabulary skills.

---

**Project:** IBM Bob Project  
**Application:** Wort Quest – German Vocabulary Trainer  
**Language:** Python