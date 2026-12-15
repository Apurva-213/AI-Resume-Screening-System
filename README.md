# HireSense AI — Resume Ranker & Job Matching

An explainable, NLP-based resume matching application that compares PDF/DOCX resumes with a job description, highlights detected skills, ranks documents using a transparent matching formula, and exports a CSV report.

> **Important:** HireSense AI is a decision-support prototype, not an automated hiring system. Its scores represent text similarity and detected skill coverage—not candidate quality, performance, or suitability. Human review is required for every hiring decision.

## Features

- Upload multiple PDF and DOCX resumes.
- Extract text from PDFs and Word documents.
- Preprocess text with spaCy (falls back to lightweight tokenization if the English model is not installed).
- Detect skills from an editable vocabulary.
- Compare job descriptions and resumes using TF-IDF and cosine similarity.
- Calculate explainable match scores and show matched/missing detected skills.
- View candidate ranking and score visualizations.
- Export results to CSV.
- Process documents in the running app session; the application does not intentionally persist uploaded files.

## Matching methodology

The baseline score is:

`Overall Match = (0.55 × TF-IDF Similarity) + (0.45 × Skill Coverage)`

Where:

- **TF-IDF similarity** is cosine similarity between the job description and each resume after preprocessing.
- **Skill coverage** is the percentage of detected job-description skills also detected in the resume.
- **Matched skills** are known skill phrases detected in both documents.
- **Missing skills** are detected in the job description but not found in the extracted resume text.

This is a transparent baseline, not a validated predictive model. Scores can change depending on document formatting, vocabulary coverage, wording, and the resumes included in the comparison. A missing skill means it was not detected in the text; it does not establish that a person lacks that skill.

## Tech stack

- Python
- Streamlit
- spaCy
- Scikit-learn (TF-IDF, cosine similarity)
- pdfplumber
- python-docx
- Pandas
- Plotly

## Project structure

```text
hiresense-ai/
├── app.py
├── src/
│   ├── __init__.py
│   ├── document_parser.py
│   ├── matcher.py
│   ├── skills.py
│   └── text_processing.py
├── tests/
│   └── test_matcher.py
├── sample_data/
│   └── sample_job_description.txt
├── .gitignore
├── README.md
└── requirements.txt
```

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/hiresense-ai.git
cd hiresense-ai
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Optional: install the full spaCy English language model for improved lemmatization:

```bash
python -m spacy download en_core_web_sm
```

Without this optional model, the application uses spaCy's English tokenizer and built-in stop-word list.

### 4. Start the application

```bash
streamlit run app.py
```

Open the local URL shown in the terminal (usually `http://localhost:8501`).

## Run tests

```bash
pytest -q
```

## Customizing the skill vocabulary

Edit `src/skills.py` and add role-specific terms to `SKILL_VOCABULARY`. The current list is a starter vocabulary, not a complete dictionary of professional skills. For best results, tune it to the job family and validate the extracted terms against representative documents.

## Current limitations

- Scanned/image-only PDFs are not OCR processed. Convert them to searchable PDFs or add an OCR pipeline.
- Skill extraction is vocabulary-based and may miss synonyms, abbreviations, and context.
- TF-IDF is lexical matching, not deep semantic understanding.
- The baseline formula is illustrative and has not been validated for hiring outcomes.
- The candidate label is the uploaded filename; the app does not attempt to infer a person's identity.
- No database, user authentication, or permanent document storage is included.

## Responsible-use and privacy notes

- Do not use protected or sensitive characteristics (such as age, gender, ethnicity, religion, disability, or health information) as ranking features.
- Do not use the score as the sole basis for screening, rejection, or hiring.
- Review original resumes and assess candidates against consistent, job-related criteria.
- Obtain appropriate permission before processing personal data and follow applicable privacy and employment laws.
- Avoid uploading confidential resumes to environments you do not control.
- For production use, add access controls, retention/deletion policies, security review, audit logs, and a documented bias evaluation.

## Internship project mapping

This project implements and extends the internship PDF's **Project 4: AI-Powered Resume Ranker**:
1. PDF resume text extraction (plus DOCX support).
2. Text preprocessing with spaCy.
3. TF-IDF vectorization.
4. Job-description matching and scoring.
5. Candidate ranking.
6. Streamlit web interface.
7. CSV export for HR review.

## Future improvements

- OCR for scanned resumes.
- Configurable required/preferred skill weighting.
- Sentence-transformer semantic similarity with transparent model documentation.
- Role-specific skill dictionaries and synonym mapping.
- Secure authentication, audit logging, and retention controls for production deployments.

## License

Add a license before public distribution. If you intend this as a portfolio project, the MIT License is a common permissive option; ensure you are comfortable with its terms before adding it.
