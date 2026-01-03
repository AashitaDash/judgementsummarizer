import pandas as pd
import numpy as np
import nltk
import re

from nltk.tokenize import sent_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer

nltk.download('punkt')

# ---------------------------------
# LOAD DATASET (USED ONLY IF CASE ID IS GIVEN)
# ---------------------------------
DATASET_PATH = "indian_supreme_court_judgments.csv"

try:
    data = pd.read_csv(DATASET_PATH)
except:
    data = None

# ---------------------------------
# TEXT CLEANING
# ---------------------------------
def clean_text(text):
    text = str(text)
    text = re.sub(r'\s+', ' ', text)
    return text.lower()

# ---------------------------------
# CORE SUMMARIZER (WORKS FOR ANY TEXT)
# ---------------------------------
def summarize_text(text, n_sentences=5):
    cleaned = clean_text(text)
    sentences = sent_tokenize(cleaned)

    if len(sentences) <= n_sentences:
        return " ".join(sentences)

    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf = vectorizer.fit_transform(sentences)

    scores = np.sum(tfidf.toarray(), axis=1)
    top_indices = scores.argsort()[-n_sentences:]
    top_indices = sorted(top_indices)

    summary = [sentences[i] for i in top_indices]
    return " ".join(summary)

# ---------------------------------
# PUBLIC FUNCTION (DATASET + NEW INPUT)
# ---------------------------------
def get_summary(case_id=None, judgment_text=None, n_sentences=5):
    """
    Returns summary for:
    1. Dataset judgment (if case_id is provided)
    2. New judgment text (if judgment_text is provided)
    """

    # Case 1: New / unseen judgment text
    if judgment_text and judgment_text.strip():
        return summarize_text(judgment_text, n_sentences)

    # Case 2: Existing dataset judgment
    if case_id and data is not None:
        row = data[data["id"] == int(case_id)]

        if len(row) == 0:
            return "Error: Case ID not found in dataset."

        text = row.iloc[0]["raw_text"]
        return summarize_text(text, n_sentences)

    return "Error: Please provide a case ID or judgment text."
