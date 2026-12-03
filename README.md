# AI Resume Analyzer

Streamlit app that scores resumes against a job description using the Claude API.

## Setup

```bash
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Mac/Linux

pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your Anthropic API key (console.anthropic.com).

## Run

```bash
streamlit run app.py
```

## Project structure

```
app.py            Streamlit UI
src/config.py     Settings and env loading
src/extractor.py  PDF / DOCX / TXT text extraction
src/analyzer.py   Prompt, Claude call, validated output
```

## Notes
- Scanned (image-only) PDFs need OCR, which is not included.
- Multi-column resumes can extract out of order.
- Use results as decision support, not as the sole basis for hiring.
