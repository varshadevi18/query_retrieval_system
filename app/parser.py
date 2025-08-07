import io
import requests
import pdfplumber
import docx
import email
from email import policy
from email.parser import BytesParser
from urllib.parse import urlparse
import os
from typing import List

def get_file_extension(url: str) -> str:
    path = urlparse(url).path
    ext = os.path.splitext(path)[1].lower()
    return ext

def extract_text_from_pdf_url(url: str) -> List[str]:
    try:
        response = requests.get(url)
        response.raise_for_status()
        file_bytes = io.BytesIO(response.content)

        docs = []

        def process_page(page):
            text = page.extract_text()
            if text:
                return [para.strip() for para in text.split('\n') if para.strip()]
            return []

        with pdfplumber.open(file_bytes) as pdf:
            for page in pdf.pages:
                docs.extend(process_page(page))

        return docs
    except Exception as e:
        print(f"PDF extraction error: {e}")
        return []

def extract_text_from_docx_url(url: str) -> List[str]:
    try:
        response = requests.get(url)
        response.raise_for_status()
        file_bytes = io.BytesIO(response.content)

        doc = docx.Document(file_bytes)
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        return paragraphs
    except Exception as e:
        print(f"DOCX extraction error: {e}")
        return []

def extract_text_from_eml_url(url: str) -> List[str]:
    try:
        response = requests.get(url)
        response.raise_for_status()
        file_bytes = io.BytesIO(response.content)

        msg = BytesParser(policy=policy.default).parse(file_bytes)
        text_parts = []

        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    text_parts.append(part.get_content())
        else:
            if msg.get_content_type() == "text/plain":
                text_parts.append(msg.get_content())

        paragraphs = []
        for text in text_parts:
            paragraphs.extend([p.strip() for p in text.split('\n') if p.strip()])
        return paragraphs

    except Exception as e:
        print(f"EML extraction error: {e}")
        return []
