from search import search

question = "What were SAP's earnings per share in 2025?"

for rank, hit in enumerate(search(question, k=30), start=1):
    has_eps = "6.14" in hit["text"]                                   # does this chunk contain SAP's 2025 EPS?
    marker = "  <-- contains 6.14 (the EPS)" if has_eps else ""
    print(f"#{rank:2}  page {hit['page']:3}  distance {hit['distance']:.3f}{marker}")