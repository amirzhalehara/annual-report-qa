import chromadb

client = chromadb.PersistentClient(path="chroma_db")       # open the database you built
collection = client.get_collection(name="sap_2025")


def search(question, k=5):
    """Find the k chunks whose meaning is closest to the question."""
    results = collection.query(query_texts=[question], n_results=k)   # embed the question + compare
    hits = []
    for doc, meta, dist in zip(results["documents"][0],
                               results["metadatas"][0],
                               results["distances"][0]):
        hits.append({"page": meta["page"], "text": doc, "distance": dist})
    return hits


if __name__ == "__main__":
    while True:                                            # keep asking until you type q
        question = input("\nYour question (or 'q' to quit): ")
        if question.lower() == "q":
            break
        for rank, hit in enumerate(search(question), start=1):
            print(f"\n#{rank}  page {hit['page']}  (distance {hit['distance']:.3f})")
            print(hit["text"][:300].replace("\n", " "))    # first 300 characters, on one line