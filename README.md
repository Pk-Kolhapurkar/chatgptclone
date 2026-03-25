## 📘 Project: Deep Research Clone 🔍

An interactive, Streamlit-based deep research assistant that guides users from a topic to a comprehensive, well-cited report. The app asks clarifying questions, plans targeted web searches, iteratively gathers evidence using OpenAI’s Responses API with web_search tools, and produces a thorough final report. Users can download the result as Markdown, TXT, or PDF.

### 🔧 Tools & Technologies
- **OpenAI (Responses API)**: Language model backbone for clarifying questions, planning queries, web-search orchestration, evaluation, and report generation.
- **Streamlit**: Simple, intuitive web UI for step-by-step research workflow.
- **ReportLab**: Converts the final report to PDF for professional sharing.
- **python-dotenv**: Optional environment variable loading for local development.

### 💡 What it does
- Prompts users to enter an OpenAI API key (kept per session, not stored) and a research topic.
- Generates 5 clarifying questions to refine intent and scope.
- Creates a research goal and 5 search queries from your answers.
- Runs iterative web searches (via OpenAI tools) until the goal is satisfied or a limit is reached.
- Produces a detailed, enriched report with:
  - Code blocks preserved (markdown fenced blocks)
  - Descriptions for images/diagrams and where to place them
  - Inline citations [n] with a reference list mapping [n] → URL
  - Actionable recommendations, examples, and best practices
- Lets you download the final report as **Markdown (.md)**, **Plain Text (.txt)**, or **PDF (.pdf)**.

### 🖥️ Quick Start

1) Create and activate a virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

2) Install dependencies
```bash
pip install -r requirements.txt
```

3) Run the app
```bash
streamlit run app.py
```

4) In the app
- Enter your OpenAI API key (or keep it in an `.env` as `OPENAI_API_KEY`, optional).
- Enter a topic, answer clarifying questions, run research, review the report.
- Download your report as **MD**, **TXT**, or **PDF**.

### 🔐 API Key Options
- In-app: Paste your key when prompted (preferred for multi-user sharing).
- Or create a local `.env` with:
```
OPENAI_API_KEY=your_openai_api_key_here
```
Note: `.env` is ignored by git by default.

### 📂 Project Structure
```
Deep Research Clone/
├── app.py                     # Streamlit app (API key → topic → questions → research → report)
├── requirements.txt           # Dependencies (OpenAI, Streamlit, dotenv, ReportLab)
├── .gitignore                 # Ignores venv, .env, caches, etc.
└── research_modules/          # (Optional) Modular engine (if you keep it)
    ├── __init__.py
    ├── config.py              # Models, tools, developer message
    └── deep_researcher.py     # Core research logic
```

### ⚙️ Configuration & Defaults
- Model: `gpt-4.1` (main research)
- Model (mini): `gpt-4.1-mini` (clarifying questions)
- Tools: `[{"type": "web_search"}]`
- These mirror the original `deep_research_clone.py` parameters.

### 🧪 Workflow Overview
1. API key → Validates and initializes the client.
2. Topic → User sets research topic.
3. Clarifying Questions → The app asks 5 questions to refine goals.
4. Plan → Generates a goal and 5 search queries.
5. Research → Iteratively searches, evaluates completeness, and expands queries if needed.
6. Report → Builds a comprehensive report; preserves code blocks; describes visuals; cites sources.
7. Download → Choose Markdown, TXT, or PDF.

### 🛠️ Troubleshooting
- PDF download requires ReportLab. If missing: `pip install reportlab`.
- Progress bar errors (values must be in [0, 1]) are handled in the app.
- If web search tool responses vary, the app still preserves the raw text in the report pipeline.

### 🚀 Deploying
- Do not commit `venv/` or `.env` (already ignored by `.gitignore`).
- To push to GitHub:
  ```bash
  git init
  git add .
  git commit -m "Initial commit: Deep Research Clone"
  git branch -M main
  git remote add origin https://github.com/<your-user>/<repo>.git
  git push -u origin main
  ```

---
Made with Streamlit and OpenAI. Preserve insights, cite sources, and share professional reports effortlessly.


