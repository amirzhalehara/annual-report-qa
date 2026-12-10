import chromadb
from ingest import load_pages, chunk_pages, PDF_PATH    # reuse YOUR functions from Stage 4

client = chromadb.PersistentClient(path="chroma_db")    # a database saved in the folder chroma_db
collection = client.get_or_create_collection(name="sap_2025")   # like a table inside it

if collection.count() > 0:
    print("Database already built. Delete the chroma_db folder to rebuild it.")
else:
    pages = load_pages(PDF_PATH)
    chunks = chunk_pages(pages)

    BATCH = 100                                         # add 100 chunks at a time
    for i in range(0, len(chunks), BATCH):
        batch = chunks[i:i + BATCH]
        collection.add(
            ids=[f"chunk-{i + j}" for j in range(len(batch))],    # a unique name per chunk
            documents=[c["text"] for c in batch],                 # the text (Chroma embeds it automatically)
            metadatas=[{"page": c["page"]} for c in batch],       # extra info we want back later
        )
        print(f"Embedded and stored {i + len(batch)} / {len(chunks)} chunks")

print(f"Chunks in the database: {collection.count()}")