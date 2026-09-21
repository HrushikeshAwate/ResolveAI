from pathlib import Path

from docx import Document as DocxDocument
from pptx import Presentation
from pypdf import PdfReader


def extract_text(file_path: Path, file_type: str) -> str:
    extension = file_path.suffix.lower()

    if extension == ".txt":
        return _extract_txt(file_path)

    if extension == ".pdf":
        return _extract_pdf(file_path)

    if extension == ".docx":
        return _extract_docx(file_path)

    if extension == ".pptx":
        return _extract_pptx(file_path)

    raise ValueError(f"Unsupported document extension: {extension}")


def _extract_txt(file_path: Path) -> str:
    return file_path.read_text(encoding="utf-8")


def _extract_pdf(file_path: Path) -> str:
    reader = PdfReader(str(file_path))

    pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n\n".join(pages)


def _extract_docx(file_path: Path) -> str:
    document = DocxDocument(str(file_path))

    paragraphs = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text:
            paragraphs.append(text)

    return "\n\n".join(paragraphs)


def _extract_pptx(file_path: Path) -> str:
    presentation = Presentation(str(file_path))

    slides = []

    for slide in presentation.slides:
        slide_text = []

        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text = shape.text.strip()

                if text:
                    slide_text.append(text)

        if slide_text:
            slides.append("\n".join(slide_text))

    return "\n\n".join(slides)
