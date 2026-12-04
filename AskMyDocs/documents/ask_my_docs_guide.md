# Ask My Docs: Project Guide

Project 6 (P6) of the AI Engineer 10-week plan.
Started: Sun Nov 22, 2026.
Rule: this file only holds things we decided together. Open questions are listed at the bottom.

---

## 1. What it is

An app where you load your own study notes and ask questions about them. It answers using only your notes, and it shows where each answer came from.

Why not just upload files to a big AI?
- Small notes: uploading works fine. Here the app is mostly for learning and your portfolio.
- Big notes (like a 100+ page thesis): the app sends only the few right pieces, so the model has less noise to get lost in.
- You control how answers look and what it says when the notes have no answer.

## 2. Who it is for

- **User:** you, with your own study notes.
- **Problem today:** you ask an AI and the answer is partly wrong, or it gives the right answer with the wrong method (not the one your class uses).
- **Main goal:** answers that follow the method in your own notes, with a source you can check.

## 3. Your documents

- Types: presentations, studies, code, stories and passages. One thesis is 100+ pages.
- Size: usually under 10 files in a session, sometimes 20.
- Language: mostly English. Some Taglish may appear.
- PDFs have real, selectable text. Some also have pictures, diagrams and formulas as images.
- Nothing is private. All notes are fine to send to the model.

## 4. Requirements (confirmed)

**Files**
- Version 1 reads PDF and Markdown. Word, slides and sheets come later.
- Files stay saved. You do not upload again each session.
- You tick which files count in a session.
- If a source page has an image the app cannot read, it says so. It does not guess.

**Questions and answers**
- Question types: "how does this work," "what is this," "explain this," "why did this turn into 5," "what does this passage mean."
- Code questions: you paste the code into the question.
- Answers are short with key points only. A "go deeper" option gives a longer answer.
- If the notes do not have the answer, the app says "not in your notes."
- Answers should follow the method found in your notes.

**Sources (every answer shows all three)**
- File name
- Page (PDF) or heading (Markdown)
- The exact text it used

**Chat**
- Full chat. You can say "what about the second one?"
- An AI first rewrites the follow-up into a full question. Then that question is embedded and searched.

**Speed and errors**
- Up to about 20 seconds per answer is fine. This is a target, not a promise.
- If Gemini returns an error (like 429), the app retries 2 or 3 times, then shows a clear message.

**Where it runs**
- Version 1 runs on your laptop, for one user.
- Going online is a later phase. It is not designed yet.

## 5. Scope

**Version 1 (build now): a command-line tool**
- PDF and Markdown reading
- Short answers + "go deeper"
- Sources on every answer
- Full chat with the rewrite step
- Choose which files count (by typing names)
- Image warning
- Retries on errors

**Version 2 (later)**
- Delete and replace files (in v1, wipe and reload)
- Offer to switch to another model after failed retries
- A web page with file checkboxes
- Word and slide files, reading images
- Going online

**Parked (not now)**
- Online sources and MCP. Reason: web sources bring in other methods, which is the same problem again. Web search is also an agent tool (P7), not RAG.

## 6. How we know it works

- Write 20 real questions from your own notes. Add 2 or 3 in Taglish.
- Pass mark: the app shows the right source for at least 18 of the 20.
- Limit: this checks the source, not the answer text. We add an answer check in Week 7 (evals).

## 7. Known risks

| Risk | What could happen |
|---|---|
| Search picks the wrong pieces | The model answers from the wrong text. This can be worse than reading everything. |
| Formulas drawn as images | Lost on read. The app warns, but it cannot read them in v1. |
| Formulas typed as text | Can come out broken, like `x2` for x squared. |
| Rewrite step guesses the wrong topic | The search then finds the wrong pieces. |
| Free Gemini tier is slow or refuses calls | Retries help, but delays can still happen. |
| Your notes are wrong | The app can only be as correct as your notes. |

## 8. Design so far

The app does two separate jobs:

1. **Load** (rare, slow): read a file, cut it into pieces, embed them, save them with their source details.
2. **Ask** (often, fast): rewrite the question, embed it, search the saved pieces, send the best pieces to Gemini, show the answer with sources.

**Order of the Ask steps (decided):**
1. Rewrite the question
2. Embed the question
3. Chroma finds the closest pieces
4. Gemini writes the answer
5. Show the answer with sources

Rewrite comes before embed. If you embed "what about the second one?", the search has no topic to match.

Each saved piece must keep: its original text, its file name, and its page or heading. This must be in from the start. Adding it later means re-saving everything.

Tools you already use (starting point, not a final decision yet): Python, Gemini, `gemini-embedding-001`, Chroma, `.env` for the API key. Final choices go into decision notes (section 10).

## 9. Roadmap

Follows your sheet's Week 6, but you can go at your own speed.

- [ ] **Step 1: Read the RAG concepts.** Draw the pipeline from memory. (Sheet: Mon Nov 30)
- [x] **Step 2: Finish the design.** Order of the Ask steps, how to cut text into pieces, what to store with each piece.
- [ ] **Step 3: Chunking.** Cut PDF and Markdown text into pieces. Keep file name, page or heading. (chunking.py)
- [ ] **Step 4: Prompt.** Write the prompt that makes Gemini answer only from the pieces and say "not in your notes." (rag_prompt.py)
- [ ] **Step 5: Sources.** Show file, page or heading, and exact text with every answer.
- [ ] **Step 6: Pipeline.** Connect Load and Ask end to end. (pipeline.py)
- [ ] **Step 7: Chat + rewrite.** Add follow-ups and the rewrite step.
- [ ] **Step 8: Image warning + retries.**
- [ ] **Step 9: Test.** Run the 20 questions. Record the score. Write down failures.
- [ ] **Step 10: Polish.** README with run steps, push to GitHub. P6 v1 done.
- [ ] **Checkpoint 6:** use the sheet's own questions.

Then Week 7: evals, using the same 20 questions to compare before and after changes.

## 10. Decision notes

### D1. How to cut text into pieces

- **Problem:** a topic can cross a page end. Cutting only at page ends splits it. Each half loses the other half.
- **PDF:** cut by size, not only by page. Add a small overlap between chunks.
- **Markdown:** cut at headings. One heading = one topic. If a section is too long, split it into smaller chunks. Each small chunk keeps the same heading.
- **Start size:** about 1000 characters per chunk.
  - 200 is too small. The chunk loses its meaning.
  - 5000 is too big. It holds many topics and search gets blurry.
- **Start overlap:** 100 to 200 characters (10 to 20 percent).
  - Too much overlap makes near-copies. Chroma returns the same text again and again. The copies push out other useful pieces.
- **These numbers are only a start.** We test them in Step 9 with the 20 questions. If the right source is missing, we change them.

### D2. What is saved with each chunk

- The original text.
- Metadata (labels saved next to the text):
  - `file` : the file name
  - `location` : for PDF, the start and end page (like "pages 4-5"). For Markdown, the heading.
- One `location` label for both file types. No empty (`None`) values, because Chroma metadata does not accept them.
- **ID:** file name + chunk number, like `notes.pdf-0`, `notes.pdf-1`.
  - The number counts across the whole file, from 0. It does not restart on each page.
  - The heading is not in the ID. It is already in `location`.

### D3. One collection for all files

- One Chroma collection holds every file.
- Each chunk has the file name as a label. When you tick files, the search filters by that label.
- Why not one collection per file: you would search many times and mix the results.

### Still to write

- How to rewrite follow-up questions

## 11. Open questions

- How to pick "the method" from your notes when several pieces show different methods.
- What counts as a "short" answer (how many sentences or lines).
- Which Gemini model to use. `gemini-2.5-flash` worked before. The 3.x models hung with 429 errors.
- Read Google's current free-tier terms once before sending any notes.
- How to rewrite follow-up questions.
- Chunk size and overlap: start numbers are set (D1). Final numbers come from the Step 9 test.
- Double load of the same file: Chroma `add()` skips an ID that already exists. Whether to use `upsert()` later is not decided. In v1 you wipe and reload.