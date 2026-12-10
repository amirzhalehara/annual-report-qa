from pypdf import PdfReader

PDF_PATH = "data/sap_2025.pdf"
CHUNK_SIZE = 1500    # characters per chunk
OVERLAP = 300        # characters shared between neighbouring chunks


def clean_text(text, page_num, total):
    """Remove the navigation menu SAP prints at the top of every page."""
    marker = f"{page_num}/{total}"           # e.g. "211/327"
    if marker in text:
        text = text.split(marker, 1)[1]      # keep only what comes AFTER the marker
    return text.strip()


def load_pages(path):
    """Read the PDF and return a list of {"page": number, "text": cleaned text}."""
    reader = PdfReader(path)
    total = len(reader.pages)
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        pages.append({"page": i + 1, "text": clean_text(text, i + 1, total)})
    return pages


def chunk_pages(pages, source="SAP Integrated Report 2025"):
    """Cut each page into overlapping chunks, each with a context header."""
    chunks = []
    for p in pages:
        text = p["text"]
        lines = text.split("\n")                                  # the page as a list of lines
        title = " | ".join(line.strip() for line in lines[:2])    # first 2 lines = the page's heading
        header = f"[{source} | page {p['page']} | {title}]\n"     # the label for every chunk
        start = 0
        while start < len(text):
            piece = text[start:start + CHUNK_SIZE]
            chunks.append({"page": p["page"], "text": header + piece})
            start += CHUNK_SIZE - OVERLAP
    return chunks


if __name__ == "__main__":
    pages = load_pages(PDF_PATH)
    chunks = chunk_pages(pages)
    print(f"{len(pages)} pages -> {len(chunks)} chunks")

    page_211 = [c for c in chunks if c["page"] == 211]
    for n, c in enumerate(page_211, start=1):
        print(f"\n===== Chunk {n} of page 211 ({len(c['text'])} characters) =====")
        print(c["text"])