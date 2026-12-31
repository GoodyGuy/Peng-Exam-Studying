# NPPE study guide

A study guide for the National Professional Practice Examination (NPPE), written for the Ontario P.Eng. licence through Professional Engineers Ontario (PEO).

**Open it here: https://goodyguy.github.io/Peng-Exam-Studying/**

It is one HTML file with no dependencies. You can also download `index.html` and open it offline.

## What is in it

- **406 practice questions** across the six syllabus areas, each with the correct answer, the reasoning, and links to the source (the Professional Engineers Act, Regulation 941, other statutes, PEO guidelines).
- **Full test mode**: a fresh random draw every time, you choose how many questions, a countdown timer, no hints, graded at the end. The full mock is 110 questions in 2 hours 30 minutes, weighted like the real exam.
- **Study mode**: submit each answer to see at once whether it is right and why. You can ask for a hint, rule out a wrong option, or reveal the answer.
- **Results**: score against the 65 pass line, score by syllabus area, and a review of every question. Missed questions are collected so you can retry them.
- **Full question pool**: browse and search every question, filter by area, source or status.
- **Study notes** for each syllabus area, with key points highlighted and split into pages sized to your screen (use Previous and Next, or the left and right arrow keys). Also summaries of the Professional Engineers Act and Regulation 941, a page of numbers to memorize, and official links.
- **Dark mode**: toggle at the bottom of the side menu.

Progress is saved in your browser only. Nothing is sent anywhere.

## The six syllabus areas

| Area | Share of the exam |
|---|---|
| I. Professionalism | 7 to 10 questions |
| II. Ethics | 17 to 21 questions |
| III. Professional Practice | 27 to 32 questions |
| IV. Law for Professional Practice | 23 to 28 questions |
| V. Professional Law | 7 to 10 questions |
| VI. Regulation of Members and Discipline Processes | 7 to 10 questions |

## Read this before relying on it

- This is a personal study aid. It is not affiliated with or endorsed by PEO, Engineers Canada or any exam provider, and it is not legal advice.
- The answers are the author's determinations, checked against the legislation. Questions where two options can be defended are tagged "Debatable" in the reasoning, with the runner-up explained.
- The law changes. The notes reflect Ontario law as consolidated in 2026, for example the 24-month experience requirement and writing the exam before applying. Always check the current text of the [Professional Engineers Act](https://www.ontario.ca/laws/statute/90p28) and [Regulation 941](https://www.ontario.ca/laws/regulation/900941), and the exam details on the [official NPPE site](https://www.nppexam.ca/).
- The real exam is scored on a scale, so a percentage here is a guide and not a prediction.

## Changing the content

Everything is built from the `src` folder into `index.html`.

| Path | What it holds |
|---|---|
| `src/app.html` | Page layout, styles and app code |
| `src/guide.json` | Exam facts, syllabus areas, source links |
| `src/content/` | Study notes and reference pages |
| `src/slides/` | Practice questions, by course part |
| `src/extra/` | Extra questions written from the legislation and syllabus |

To add a question, append an entry to a file in `src/extra/`:

```json
{
  "area": "V",
  "topic": "Short topic label",
  "q": "The question?",
  "o": ["Option one", "Option two", "Option three", "Option four"],
  "a": 1,
  "why": "Why the answer is right and the others are not.",
  "hint": "A nudge that does not give the answer away.",
  "refs": ["PEA:s. 12(2)"]
}
```

`a` is the position of the correct option, counting from 0. Each `refs` entry is a key from `sources` in `src/guide.json`, with an optional locator after the colon.

Then rebuild (needs Python 3, no packages):

```
python build.py
```

The build stops with a list of errors if a question is malformed, for example an answer index out of range or an unknown reference. Commit and push, and GitHub Pages republishes within about a minute.
