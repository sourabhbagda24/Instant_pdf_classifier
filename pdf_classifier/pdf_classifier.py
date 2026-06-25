"""
PDF Document Classifier
=======================
Automatically categorizes PDF documents into predefined categories using
text extraction and keyword-based NLP classification.

Usage:
    python pdf_classifier.py --input_dir input_pdfs --output output/results.csv

Author: Upwork Deliverable
"""

import os
import re
import csv
import json
import logging
import argparse
from pathlib import Path
from typing import Optional

import pdfplumber
import pandas as pd
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import nltk

# --- Ensure NLTK data is available ---
for resource in ["stopwords", "punkt", "punkt_tab"]:
    try:
        nltk.data.find(f"tokenizers/{resource}" if "punkt" in resource else f"corpora/{resource}")
    except LookupError:
        nltk.download(resource, quiet=True)

# ─────────────────────────────────────────
# LOGGING SETUP
# ─────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────
# CATEGORY DEFINITIONS
# Each category has weighted keywords.
# Add / edit categories freely here.
# ─────────────────────────────────────────
CATEGORIES: dict[str, dict] = {
    "Invoice": {
        "keywords": [
            "invoice", "bill", "payment", "amount due", "total", "subtotal",
            "tax", "billing", "purchase order", "receipt", "due date",
            "net 30", "net 60", "payable", "remittance", "bank account",
        ],
        "weight": 1.0,
    },
    "Medical Report": {
        "keywords": [
            "patient", "diagnosis", "prescription", "doctor", "hospital",
            "medical", "symptoms", "treatment", "medication", "health",
            "clinical", "physician", "nurse", "surgery", "blood pressure",
            "heart rate", "mg", "dosage", "follow-up", "referral",
        ],
        "weight": 1.0,
    },
    "Legal Document": {
        "keywords": [
            "agreement", "contract", "terms", "conditions", "hereby",
            "whereas", "party", "parties", "clause", "liability", "law",
            "jurisdiction", "signed", "witness", "indemnity", "breach",
            "termination", "confidentiality", "obligations", "governed",
        ],
        "weight": 1.0,
    },
    "Resume / CV": {
        "keywords": [
            "resume", "curriculum vitae", "cv", "experience", "education",
            "skills", "employment", "work history", "objective", "summary",
            "references", "certification", "linkedin", "bachelor", "master",
            "university", "college", "degree", "internship", "achievements",
        ],
        "weight": 1.0,
    },
    "Financial Report": {
        "keywords": [
            "revenue", "profit", "loss", "balance sheet", "income statement",
            "cash flow", "assets", "liabilities", "equity", "earnings",
            "fiscal", "quarterly", "annual report", "ebitda", "eps",
            "dividend", "shareholder", "audit", "financial", "expenditure",
        ],
        "weight": 1.0,
    },
    "Research Paper": {
        "keywords": [
            "abstract", "introduction", "methodology", "conclusion",
            "references", "research", "study", "analysis", "hypothesis",
            "experiment", "results", "journal", "paper", "literature",
            "algorithm", "dataset", "findings", "authors", "doi", "citation",
        ],
        "weight": 1.0,
    },
}

UNKNOWN_LABEL = "Unknown / Other"


# ─────────────────────────────────────────
# TEXT EXTRACTION
# ─────────────────────────────────────────
def extract_text_from_pdf(filepath: str) -> tuple[Optional[str], Optional[str]]:
    """
    Extract text from a PDF using pdfplumber.

    Returns:
        (text, error_message) — one of which will be None.
    """
    try:
        text_pages = []
        with pdfplumber.open(filepath) as pdf:
            if not pdf.pages:
                return None, "PDF has no pages."
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_pages.append(page_text)

        full_text = "\n".join(text_pages).strip()
        if not full_text:
            return None, "PDF is empty or contains only images (no extractable text)."
        return full_text, None

    except Exception as exc:
        err = str(exc).lower()
        if "encrypt" in err or "password" in err:
            return None, "PDF is encrypted / password-protected."
        return None, f"Failed to read PDF: {exc}"


# ─────────────────────────────────────────
# TEXT PREPROCESSING
# ─────────────────────────────────────────
_STOP_WORDS = set(stopwords.words("english"))


def preprocess_text(text: str) -> list[str]:
    """
    Clean, tokenize, and remove stop-words from raw text.
    Returns a list of lowercase alpha tokens.
    """
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)   # keep only letters + spaces
    text = re.sub(r"\s+", " ", text).strip()

    tokens = word_tokenize(text)
    tokens = [t for t in tokens if t.isalpha() and t not in _STOP_WORDS and len(t) > 2]
    return tokens


# ─────────────────────────────────────────
# CLASSIFICATION
# ─────────────────────────────────────────
def classify_text(text: str) -> tuple[str, float]:
    """
    Classify document text into a predefined category using keyword scoring.

    Returns:
        (category_label, confidence_score 0-1)
    """
    tokens = preprocess_text(text)
    token_set = set(tokens)
    token_text = " ".join(tokens)

    scores: dict[str, float] = {}

    for category, config in CATEGORIES.items():
        keywords = config["keywords"]
        weight = config["weight"]
        score = 0.0

        for kw in keywords:
            kw_lower = kw.lower()
            # exact token match
            if kw_lower in token_set:
                score += 1.0
            # multi-word phrase match in full token string
            elif " " in kw_lower and kw_lower in token_text:
                score += 1.5  # phrase matches are more specific

        scores[category] = round(score * weight, 3)

    if not scores or max(scores.values()) == 0:
        return UNKNOWN_LABEL, 0.0

    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]
    total_score = sum(scores.values())
    confidence = round(best_score / total_score, 3) if total_score else 0.0

    # Require a minimum confidence threshold
    if confidence < 0.25:
        return UNKNOWN_LABEL, confidence

    return best_category, confidence


# ─────────────────────────────────────────
# MAIN PIPELINE
# ─────────────────────────────────────────
def classify_pdfs(input_dir: str, output_path: str, output_format: str = "csv") -> None:
    """
    Process all PDFs in input_dir and save results to output_path.

    Args:
        input_dir: Folder containing PDF files.
        output_path: Path for the output file (CSV or JSON).
        output_format: "csv" or "json".
    """
    pdf_files = sorted(Path(input_dir).glob("*.pdf"))
    if not pdf_files:
        logger.warning(f"No PDF files found in '{input_dir}'.")
        return

    logger.info(f"Found {len(pdf_files)} PDF file(s) in '{input_dir}'.")
    results = []

    for pdf_path in pdf_files:
        filename = pdf_path.name
        logger.info(f"Processing: {filename}")

        text, error = extract_text_from_pdf(str(pdf_path))

        if error:
            logger.warning(f"  ⚠  {filename}: {error}")
            results.append({
                "filename": filename,
                "category": "ERROR",
                "confidence": None,
                "error": error,
            })
            continue

        category, confidence = classify_text(text)
        logger.info(f"  ✓  {filename}  →  {category}  (confidence: {confidence:.0%})")
        results.append({
            "filename": filename,
            "category": category,
            "confidence": confidence,
            "error": None,
        })

    # Save output
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    if output_format == "json":
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
    else:
        df = pd.DataFrame(results)
        df.to_csv(output_path, index=False)

    logger.info(f"\nResults saved → {output_path}")
    _print_summary(results)


def _print_summary(results: list[dict]) -> None:
    """Print a simple summary table to the console."""
    print("\n" + "=" * 60)
    print(f"{'FILENAME':<35} {'CATEGORY':<20} {'CONF':>5}")
    print("-" * 60)
    for r in results:
        conf = f"{r['confidence']:.0%}" if r["confidence"] is not None else "N/A"
        print(f"{r['filename']:<35} {r['category']:<20} {conf:>5}")
    print("=" * 60)

    # Category distribution
    from collections import Counter
    dist = Counter(r["category"] for r in results)
    print("\nCategory Distribution:")
    for cat, count in dist.most_common():
        print(f"  {cat}: {count} file(s)")
    print()


# ─────────────────────────────────────────
# CLI ENTRY POINT
# ─────────────────────────────────────────
def parse_args():
    parser = argparse.ArgumentParser(
        description="Classify PDF documents into predefined categories."
    )
    parser.add_argument(
        "--input_dir",
        default="input_pdfs",
        help="Folder containing PDF files (default: input_pdfs)",
    )
    parser.add_argument(
        "--output",
        default="output/results.csv",
        help="Output file path (default: output/results.csv)",
    )
    parser.add_argument(
        "--format",
        choices=["csv", "json"],
        default="csv",
        help="Output format: csv or json (default: csv)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    classify_pdfs(
        input_dir=args.input_dir,
        output_path=args.output,
        output_format=args.format,
    )
