"""
PEC-AccrediAI
Document Processing Module
Version 1.0

Supports PDF, DOCX, best-effort OCR,
document chunking and source traceability.
"""

import io
import re

import fitz
import pytesseract
from PIL import Image
from docx import Document


# ----------------------------------------
# CONFIGURATION
# ----------------------------------------

CHUNK_SIZE = 1800
CHUNK_OVERLAP = 250
MIN_PAGE_TEXT = 40
MAX_FILE_SIZE_MB = 25
MAX_OCR_PAGES = 20


# ----------------------------------------
# TEXT CLEANING
# ----------------------------------------

def clean_text(text):
    """Clean extracted text while preserving paragraphs."""

    if not text:
        return ""

    text = text.replace("\x00", "")
    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# ----------------------------------------
# OCR PROCESSING
# ----------------------------------------

def perform_ocr(page):
    """Extract text from a scanned PDF page."""

    pixmap = page.get_pixmap(dpi=200, alpha=False)

    image = Image.open(
        io.BytesIO(pixmap.tobytes("png"))
    )

    text = pytesseract.image_to_string(
        image,
        lang="eng",
        timeout=30
    )

    return clean_text(text)


# ----------------------------------------
# PDF PROCESSING
# ----------------------------------------

def extract_pdf(file_bytes, filename, enable_ocr=True):
    """Extract PDF text with page references."""

    records = []
    warnings = []
    ocr_count = 0

    with fitz.open(
        stream=file_bytes,
        filetype="pdf"
    ) as pdf:

        if pdf.needs_pass:
            raise ValueError(
                "Password-protected PDF is not supported."
            )

        for page_number, page in enumerate(pdf, start=1):

            try:
                text = clean_text(
                    page.get_text("text", sort=True)
                )

                method = "PDF text"

                if len(text) < MIN_PAGE_TEXT:

                    if enable_ocr and ocr_count < MAX_OCR_PAGES:

                        ocr_count += 1

                        try:
                            ocr_text = perform_ocr(page)

                            if len(ocr_text) > len(text):
                                text = ocr_text
                                method = "OCR"

                        except Exception as error:
                            warnings.append(
                                f"{filename}, page {page_number}: "
                                f"OCR failed: {error}"
                            )

                    elif enable_ocr:
                        warnings.append(
                            f"{filename}, page {page_number}: "
                            "OCR page limit reached."
                        )

                if len(text) < MIN_PAGE_TEXT:
                    warnings.append(
                        f"{filename}, page {page_number}: "
                        "Limited readable text. "
                        "Manual verification may be required."
                    )

                if text:
                    records.append({
                        "filename": filename,
                        "page": page_number,
                        "location": f"Page {page_number}",
                        "text": text,
                        "method": method
                    })

            except Exception as error:
                warnings.append(
                    f"{filename}, page {page_number}: "
                    f"Extraction failed: {error}"
                )

    return records, warnings


# ----------------------------------------
# DOCX PROCESSING
# ----------------------------------------

def extract_docx(file_bytes, filename):
    """Extract paragraphs and tables from Word files."""

    document = Document(io.BytesIO(file_bytes))

    records = []
    warnings = []

    current_section = "Document body"
    paragraph_number = 0

    for paragraph in document.paragraphs:

        paragraph_number += 1
        text = clean_text(paragraph.text)

        if not text:
            continue

        if paragraph.style.name.startswith("Heading"):
            current_section = text

        records.append({
            "filename": filename,
            "page": None,
            "location": (
                f"{current_section}, "
                f"Paragraph {paragraph_number}"
            ),
            "text": text,
            "method": "DOCX text"
        })

    # Extract tables

    for table_number, table in enumerate(
        document.tables, start=1
    ):

        rows = []

        for row in table.rows:

            cells = [
                clean_text(cell.text)
                for cell in row.cells
            ]

            if any(cells):
                rows.append(" | ".join(cells))

        table_text = "\n".join(rows)

        if table_text:
            records.append({
                "filename": filename,
                "page": None,
                "location": f"Table {table_number}",
                "text": table_text,
                "method": "DOCX table"
            })

    if not records:
        warnings.append(
            f"{filename}: No readable text found."
        )

    if document.inline_shapes:
        warnings.append(
            f"{filename}: Embedded images may contain "
            "additional evidence not extracted."
        )

    return records, warnings


# ----------------------------------------
# TEXT CHUNKING
# ----------------------------------------

def chunk_text(
    text,
    chunk_size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):
    """Divide long text into overlapping chunks."""

    text = clean_text(text)

    if not text:
        return []

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk configuration.")

    chunks = []
    start = 0

    while start < len(text):

        end = min(start + chunk_size, len(text))

        if end < len(text):

            boundary = text.rfind(
                " ",
                start + chunk_size // 2,
                end
            )

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(start + 1, end - overlap)

    return chunks


# ----------------------------------------
# PROCESS SINGLE DOCUMENT
# ----------------------------------------

def process_document(
    uploaded_file,
    document_type="PEC",
    enable_ocr=True
):
    """Process one uploaded PDF or DOCX document."""

    filename = uploaded_file.name
    file_bytes = uploaded_file.getvalue()

    file_size_mb = len(file_bytes) / (1024 * 1024)

    if file_size_mb > MAX_FILE_SIZE_MB:
        raise ValueError(
            f"{filename} exceeds the "
            f"{MAX_FILE_SIZE_MB} MB file limit."
        )

    if filename.lower().endswith(".pdf"):

        records, warnings = extract_pdf(
            file_bytes,
            filename,
            enable_ocr
        )

    elif filename.lower().endswith(".docx"):

        records, warnings = extract_docx(
            file_bytes,
            filename
        )

    else:
        raise ValueError(
            f"Unsupported file format: {filename}"
        )

    chunks = []

    for record in records:

        text_chunks = chunk_text(record["text"])

        for text_chunk in text_chunks:

            chunk_id = (
                f"{document_type}-"
                f"{filename}-"
                f"{len(chunks) + 1}"
            )

            chunks.append({
                "chunk_id": chunk_id,
                "document_type": document_type,
                "filename": record["filename"],
                "page": record["page"],
                "location": record["location"],
                "text": text_chunk,
                "method": record["method"]
            })

    return chunks, warnings


# ----------------------------------------
# PROCESS MULTIPLE DOCUMENTS
# ----------------------------------------

def process_documents(
    uploaded_files,
    document_type="PEC",
    enable_ocr=True
):
    """Process multiple uploaded documents."""

    all_chunks = []
    all_warnings = []
    summaries = []

    for uploaded_file in uploaded_files:

        try:

            chunks, warnings = process_document(
                uploaded_file,
                document_type,
                enable_ocr
            )

            all_chunks.extend(chunks)
            all_warnings.extend(warnings)

            summaries.append({
                "Document": uploaded_file.name,
                "Type": document_type,
                "Chunks": len(chunks),
                "Characters": sum(
                    len(chunk["text"])
                    for chunk in chunks
                ),
                "Status": (
                    "Processed"
                    if chunks and not warnings
                    else "Processed with warnings"
                    if chunks
                    else "No readable text"
                )
            })

        except Exception as error:

            all_warnings.append(
                f"{uploaded_file.name}: {error}"
            )

            summaries.append({
                "Document": uploaded_file.name,
                "Type": document_type,
                "Chunks": 0,
                "Characters": 0,
                "Status": "Failed"
            })

    return all_chunks, summaries, all_warnings


# ----------------------------------------
# SOURCE REFERENCE
# ----------------------------------------

def format_source(chunk):
    """Create a human-readable evidence reference."""

    return (
        f"{chunk['filename']} — "
        f"{chunk['location']}"
    )
