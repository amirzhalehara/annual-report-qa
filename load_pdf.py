from pypdf import PdfReader

PDF_PATH = "data/sap_2025.pdf"

reader = PdfReader(PDF_PATH)                 # open the PDF
print(f"Pages: {len(reader.pages)}")

pages = []
for i, page in enumerate(reader.pages):      # go through every page; i counts 0, 1, 2...
    text = page.extract_text() or ""         # get the text; "" if the page is only an image
    pages.append({"page": i + 1, "text": text})   # +1 because humans count pages from 1

print(f"Characters on page 211: {len(pages[210]['text'])}")
print(pages[210]["text"][:2000])               # show the first 1000 characters of page 10

print("--- Pages that mention the income statement ---")
for p in pages:
    clean = " ".join(p["text"].split()).lower()    # remove line breaks + extra spaces, make lowercase
    if "income statement" in clean:
        print(p["page"])