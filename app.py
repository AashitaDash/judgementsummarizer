from flask import Flask, render_template, request, jsonify, make_response
from fpdf import FPDF
import pandas as pd
import nltk
import re
import numpy as np
from nltk.tokenize import sent_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from datetime import datetime

# ----------------------------------------
# FLASK APP
# ----------------------------------------
app = Flask(__name__)

# ----------------------------------------
# NLTK SETUP
# ----------------------------------------
nltk.download("punkt")

# ----------------------------------------
# LOAD DATASET (CASE ID BASED)
# ----------------------------------------
DATASET_PATH = "indian_supreme_court_judgments.csv"

df = pd.read_csv(DATASET_PATH)
df["id"] = df["id"].astype(str)

# ----------------------------------------
# TEXT CLEANING
# ----------------------------------------
def clean_text(text):
    text = str(text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# ----------------------------------------
# FETCH JUDGMENT USING CASE ID
# ----------------------------------------
def get_judgment_by_case_id(case_id):
    row = df[df["id"] == str(case_id)]
    if row.empty:
        return None
    return str(row.iloc[0]["raw_text"])

# ----------------------------------------
# TF-IDF BASED SUMMARIZER (REAL ML)
# ----------------------------------------
def summarize_text(text, n_sentences=5):
    text = clean_text(text)
    sentences = sent_tokenize(text)

    if len(sentences) == 0:
        return ["No valid content found for summarization."]

    if len(sentences) <= n_sentences:
        return sentences

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(sentences)

    sentence_scores = np.sum(tfidf_matrix.toarray(), axis=1)
    top_indices = sentence_scores.argsort()[-n_sentences:]
    top_indices = sorted(top_indices)

    summary = [sentences[i] for i in top_indices]
    return summary

# ----------------------------------------
# PDF GENERATION
# ----------------------------------------
def generate_pdf(case_id, n_sentences, summary):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Indian Supreme Court Judgment Summary", ln=True, align="C")
    pdf.ln(8)

    pdf.set_font("Arial", size=12)
    pdf.cell(0, 8, f"Case ID: {case_id if case_id else 'User Provided Text'}", ln=True)
    pdf.cell(0, 8, f"Summary Length: {n_sentences} sentences", ln=True)
    pdf.ln(6)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Summary:", ln=True)

    pdf.set_font("Arial", size=12)
    for i, sentence in enumerate(summary, 1):
        pdf.multi_cell(0, 8, f"{i}. {sentence}")

    pdf.ln(8)
    pdf.set_font("Arial", "I", 9)
    pdf.multi_cell(
        0, 6,
        "Disclaimer: This summary is generated using an automated NLP system "
        "for academic and research purposes only. Not legal advice."
    )

    return pdf.output(dest="S").encode("latin1")

# ----------------------------------------
# ROUTES
# ----------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/summarize", methods=["POST"])
def api_summarize():
    data = request.get_json()

    case_id = data.get("case_id")
    judgment_text = data.get("judgment_text")
    n_sentences = int(data.get("n_sentences", 5))

    # MODE 1: User pasted judgment text
    if judgment_text and judgment_text.strip():
        text_to_summarize = judgment_text

    # MODE 2: User provided Case ID
    elif case_id:
        text_to_summarize = get_judgment_by_case_id(case_id)
        if not text_to_summarize:
            return jsonify({
                "success": False,
                "message": "Case ID not found in the database."
            })

    else:
        return jsonify({
            "success": False,
            "message": "Please provide either Case ID or Judgment Text."
        })

    summary = summarize_text(text_to_summarize, n_sentences)

    return jsonify({
        "success": True,
        "summary": summary,
        "case_id": case_id,
        "n_sentences": n_sentences
    })

@app.route("/api/download_pdf", methods=["POST"])
def api_download_pdf():
    data = request.get_json()

    case_id = data.get("case_id")
    n_sentences = data.get("n_sentences")
    summary = data.get("summary")

    if not summary:
        return jsonify({"success": False, "message": "No summary provided."})

    pdf_content = generate_pdf(case_id, n_sentences, summary)

    response = make_response(pdf_content)
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = (
        f"attachment; filename=judgment_summary_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    return response

# ----------------------------------------
# RUN SERVER
# ----------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
