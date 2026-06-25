# PDF Document Classifier

Automatically categorizes PDF files into predefined categories using text extraction and NLP-based keyword scoring.

---

## Supported Categories

| Category         | Example Documents                     |
|------------------|---------------------------------------|
| Invoice          | Bills, payment receipts, purchase orders |
| Medical Report   | Patient records, prescriptions, lab reports |
| Legal Document   | Contracts, agreements, NDAs           |
| Resume / CV      | Job applications, CVs                 |
| Financial Report | Balance sheets, income statements, audits |
| Research Paper   | Academic papers, journal articles     |
| Unknown / Other  | Documents that don't match any category |

---

## Setup

### 1. Install Python (3.8 or higher required)
Download from https://www.python.org/downloads/

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. (First run only) Download NLTK data
The script does this automatically on first run. If you see errors, run:
```python
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt')"
```

---

## Usage

### Step 1 — Add your PDFs
Place all PDF files you want to classify inside the `input_pdfs/` folder.

### Step 2 — Run the classifier

**Basic usage (outputs CSV):**
```bash
python pdf_classifier.py
```

**Custom input/output paths:**
```bash
python pdf_classifier.py --input_dir my_pdfs --output results/output.csv
```

**Output as JSON:**
```bash
python pdf_classifier.py --format json --output output/results.json
```

**All options:**
```
--input_dir   Folder with PDF files      (default: input_pdfs)
--output      Output file path           (default: output/results.csv)
--format      Output format: csv/json    (default: csv)
```

---

## Demo (Sample PDFs)

Generate the included sample PDFs and run the classifier:
```bash
python create_sample_pdfs.py
python pdf_classifier.py
```

---

## Output Format

### CSV (`output/results.csv`)
```
filename,category,confidence,error
invoice_2024_001.pdf,Invoice,0.412,
patient_report_john_doe.pdf,Medical Report,0.387,
encrypted_file.pdf,ERROR,,PDF is encrypted / password-protected.
```

### JSON (`output/results.json`)
```json
[
  {
    "filename": "invoice_2024_001.pdf",
    "category": "Invoice",
    "confidence": 0.412,
    "error": null
  }
]
```

**Confidence Score:** A value between 0 and 1 showing how strongly the document matches its assigned category. Higher is more certain.

---

## Error Handling

The script gracefully handles:
- **Encrypted PDFs** — Reports as `ERROR` with message "PDF is encrypted / password-protected."
- **Empty PDFs** — Reports as `ERROR` with message "PDF is empty or contains only images."
- **Corrupted files** — Reports as `ERROR` with the specific read error.
- **Image-only PDFs** — Reports as `ERROR` (no OCR; use pytesseract for scanned docs).

---

## Project Structure

```
pdf_classifier/
├── pdf_classifier.py        ← Main script
├── create_sample_pdfs.py    ← Generates demo PDFs
├── requirements.txt         ← Python dependencies
├── README.md                ← This file
├── input_pdfs/              ← Put your PDFs here
│   ├── invoice_2024_001.pdf
│   ├── patient_report_john_doe.pdf
│   └── ...
└── output/
    └── results.csv          ← Classification results
```

---

## Customizing Categories

To add or modify categories, edit the `CATEGORIES` dictionary in `pdf_classifier.py`:

```python
CATEGORIES = {
    "My New Category": {
        "keywords": ["keyword1", "keyword2", "multi word phrase"],
        "weight": 1.0,
    },
    ...
}
```

- Add as many keywords as needed — more = better accuracy.
- Phrases (multiple words) are scored higher than single keywords.
- `weight` can be increased (e.g., `1.5`) to prioritize a category.

---

## Requirements

- Python 3.8+
- pdfplumber
- pypdf
- pandas
- nltk
- reportlab (only for generating sample PDFs)
