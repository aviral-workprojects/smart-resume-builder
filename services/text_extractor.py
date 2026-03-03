import os
import pdfplumber
import docx


def extract_text_from_file(file_path: str) -> str:
    """
    Extract text from PDF / DOCX / TXT resume.
    SAFE + ERROR FREE
    """

    if not file_path or not os.path.exists(file_path):
        return ""

    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        return _extract_from_pdf(file_path)

    if ext in [".doc", ".docx"]:
        return _extract_from_docx(file_path)

    if ext == ".txt":
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except Exception:
            return ""

    return ""


def _extract_from_pdf(file_path: str) -> str:
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception:
        pass
    return text


def _extract_from_docx(file_path: str) -> str:
    text = []
    try:
        document = docx.Document(file_path)
        for para in document.paragraphs:
            if para.text:
                text.append(para.text)
    except Exception:
        pass
    return "\n".join(text)


# 🔁 BACKWARD COMPATIBILITY (VERY IMPORTANT)
def extract_text_from_resume(file_path: str) -> str:
    return extract_text_from_file(file_path)
