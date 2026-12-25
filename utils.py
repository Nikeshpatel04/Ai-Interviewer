import os

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader


# Load .env values once when this module is imported.
load_dotenv()


# Return an API key from environment or Streamlit secrets.
def get_key(name):
    value = os.getenv(name)
    if value:
        return value
    try:
        value = st.secrets[name]
    except Exception:
        value = None
    if not value:
        raise Exception(f"A required API key is missing. Open your .env file, add {name}, and restart the app.")
    return value


# Read plain text from an uploaded PDF and reject unusable PDFs.
def read_resume(uploaded_file):
    file_name = getattr(uploaded_file, "name", "")
    if not str(file_name).lower().endswith(".pdf"):
        raise Exception("That file is not a PDF. Please upload your resume as a .pdf file.")
    try:
        reader = PdfReader(uploaded_file)
        if reader.is_encrypted:
            raise Exception("I couldn't open this PDF. It may be damaged or password-protected. Please try another file.")
        pages = [(page.extract_text() or "") for page in reader.pages]
    except Exception:
        raise Exception("I couldn't open this PDF. It may be damaged or password-protected. Please try another file.")
    text = "\n\n".join(pages).strip()
    if len(text) < 100:
        raise Exception("I couldn't find any text in this PDF. It may be a scanned picture. Please upload a PDF where you can select and copy the text.")
    return text[:6000]


# Remove line breaks and extra spaces, then limit the text length.
def clean_one_line(text, max_length):
    cleaned = " ".join(str(text).split())
    return cleaned[:max_length]
