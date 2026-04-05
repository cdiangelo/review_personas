"""Utilities for extracting text content from uploaded files."""

import base64
import io

from docx import Document
from openpyxl import load_workbook
from pptx import Presentation
from PIL import Image

MAX_TEXT_LENGTH = 50_000
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
DOC_EXTENSIONS = {".docx", ".xlsx", ".pptx"}


def extract_from_docx(file_bytes: bytes) -> str:
    doc = Document(io.BytesIO(file_bytes))
    parts = []

    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text)

    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            parts.append(" | ".join(cells))

    return "\n".join(parts)


def extract_from_xlsx(file_bytes: bytes) -> str:
    wb = load_workbook(io.BytesIO(file_bytes), data_only=True)
    parts = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        parts.append(f"--- Sheet: {sheet_name} ---")
        for row in ws.iter_rows(values_only=True):
            cells = [str(c) if c is not None else "" for c in row]
            parts.append("\t".join(cells))

    return "\n".join(parts)


def extract_from_pptx(file_bytes: bytes) -> str:
    prs = Presentation(io.BytesIO(file_bytes))
    parts = []

    for i, slide in enumerate(prs.slides, 1):
        parts.append(f"--- Slide {i} ---")
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    if para.text.strip():
                        parts.append(para.text)
            if shape.has_table:
                for row in shape.table.rows:
                    cells = [cell.text.strip() for cell in row.cells]
                    parts.append(" | ".join(cells))

    return "\n".join(parts)


def resize_image_if_needed(image_bytes: bytes, max_dim: int = 1568) -> bytes:
    img = Image.open(io.BytesIO(image_bytes))
    if max(img.size) > max_dim:
        ratio = max_dim / max(img.size)
        new_size = (int(img.size[0] * ratio), int(img.size[1] * ratio))
        img = img.resize(new_size, Image.LANCZOS)
    buf = io.BytesIO()
    fmt = img.format or "PNG"
    img.save(buf, format=fmt)
    return buf.getvalue()


def get_media_type(ext: str) -> str:
    mapping = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    return mapping.get(ext, "image/png")


def extract_file_content(uploaded_file) -> tuple[str, bool, bytes | None]:
    """Extract content from an uploaded file.

    Returns (text_or_base64, is_image, raw_image_bytes).
    For images: (base64_string, True, raw_bytes)
    For documents: (extracted_text, False, None)
    """
    name = uploaded_file.name.lower()
    file_bytes = uploaded_file.read()
    ext = "." + name.rsplit(".", 1)[-1] if "." in name else ""

    if ext in IMAGE_EXTENSIONS:
        resized = resize_image_if_needed(file_bytes)
        b64 = base64.standard_b64encode(resized).decode("utf-8")
        return b64, True, file_bytes

    if ext == ".docx":
        text = extract_from_docx(file_bytes)
    elif ext == ".xlsx":
        text = extract_from_xlsx(file_bytes)
    elif ext == ".pptx":
        text = extract_from_pptx(file_bytes)
    else:
        try:
            text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            text = "(Unable to extract text from this file type)"

    if len(text) > MAX_TEXT_LENGTH:
        text = text[:MAX_TEXT_LENGTH] + "\n\n[... truncated due to length ...]"

    return text, False, None
