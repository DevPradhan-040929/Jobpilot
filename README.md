# Resume → Interview Q&A (GenAI)

A fast, recruiter-friendly Generative AI project:
- Upload a **resume (PDF)**.
- Paste a **Job Description (JD)**.
- Get **tailored interview questions** (tech + behavioral).
- Practice answers and receive **AI coaching** (score, tips, improved phrasing).

## ✅ Why this is recruiter-ready
- Real-world workflow (ATS vibes): **skills overlap & gap analysis**.
- **Question generation** via LLM if API key is set; else **smart heuristics** (still works).
- **Answer coaching** with STAR hints & metric checks.

## 🔧 Quick Start (≤ 5 minutes)
```bash
# 1) Create & activate a virtual environment (recommended)
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) (Optional) Use OpenAI for best results
# PowerShell (Windows)
setx OPENAI_API_KEY "your_api_key_here"
# macOS/Linux
export OPENAI_API_KEY="your_api_key_here"

# 4) Run
python app.py
```

Gradio will print a **local URL** (e.g., http://127.0.0.1:7860). Open it in your browser.

## 🧠 How it works
- **Resume parsing**: reads PDF text, finds sections, extracts skills using a curated vocab.
- **JD parsing**: detects required skills from the same vocab.
- **Overlap & gap**: shows intersecting and missing skills.
- **Question generation**: 
  - If `OPENAI_API_KEY` is set → uses GPT (`gpt-4o-mini`) for crisp JSON questions.
  - Else → rule-based generation from projects, skills, and gaps.
- **Answer coaching**:
  - If OpenAI available → LLM scores & rewrites using STAR.
  - Else → heuristic score using length, metrics, STAR keywords, and skill alignment.

## 📝 Notes
- Works offline (heuristics) if you don't have an API key.
- For best demo impact, set your `OPENAI_API_KEY` to showcase GenAI.
- You can extend the **skill vocabulary** in `app.py` easily.

## 🧩 Ideas to Extend
- Add **speech**: record answer, transcribe with Whisper, then coach.
- Add **vector memory**: track previous Q&A per user with FAISS.
- Export a **PDF report** with questions, answers, and feedback.
- Multi-model support (Llama via Ollama / HuggingFace).

---

Built fast for demos & faculty submissions. Good luck! 🚀
