# Ask My Docs

A command-line app. You load your own study notes and ask questions about them. It answers using only your notes and shows where each answer came from.

It reads PDF and Markdown files. Every answer shows the file name, the page or heading, and the exact text it used. If your notes do not have the answer, it says "not in your notes."

## What you need

- Python 3.10 or newer
- A free Gemini API key from Google AI Studio

## Setup

1. Install the packages:

```
pip install google-genai chromadb pypdf python-dotenv
```

2. Make a file named `.env` in the project folder. Put your key in it:

```
GEMINI_API_KEY=your_key_here
```

Never share this file. It is not pushed to GitHub.

## How to run

1. Put your PDF and Markdown files in `AskMyDocs/documents`.
2. Run this from the `ai-engineer-journey` folder:

```
python -m AskMyDocs.pipeline
```

3. Type a question. Type `quit` to stop.

You can ask follow-up questions like "what about the second one?". The app rewrites them into full questions first.

## How it works

The app does two jobs.

**Load (rare, slow):**
1. Read the file.
2. Cut the text into pieces (about 1000 characters, 150 overlap). Markdown is cut at headings.
3. Embed each piece with `gemini-embedding-001`.
4. Save the pieces in Chroma with the file name and the page or heading.

**Ask (often, fast):**
1. Rewrite the question so it stands alone.
2. Embed the question.
3. Chroma finds the 3 closest pieces.
4. `gemini-2.5-flash` writes a short answer from those pieces only.
5. The app shows the answer and its sources.

## Good to know

- If a source page has a picture, the app warns you. It cannot read images in this version.
- If Gemini returns an error like 429, the app tries again up to 3 times.
- Chroma skips pieces that already exist. To reload a file, delete the `notes_db` folder first.
- It is only as correct as your notes.

## Test result

20 real questions from my own notes. The right file came back for 19 of 20.

## Not done yet

- Delete and replace single files
- Word and slide files
- Reading images and formulas
- A web page