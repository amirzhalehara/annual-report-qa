from search import search

# Test questions + the page(s) where the answer really is (checked by you in the PDF)
TESTS = [
    ("What was SAP's operating profit in 2025 compared to 2024?", {211}),
    ("What was SAP's total revenue in 2025?", {211}),
    ("How much did SAP spend on research and development in 2025?", {63, 211}),
    ("What were SAP's restructuring expenses in 2024?", {62, 211}),
    ("What were SAP's earnings per share in 2025?", {65, 211, 251, 321}),
]

K = 12        # the same number of chunks answer.py uses
found = 0

for question, good_pages in TESTS:
    pages = [hit["page"] for hit in search(question, k=K)]           # pages the search returned, in rank order
    hit_rank = next((i + 1 for i, p in enumerate(pages) if p in good_pages), None)
    ok = hit_rank is not None
    found += ok                                                      # True counts as 1, False as 0
    print(f"{'✅' if ok else '❌'}  rank {hit_rank or '-':>2}  {question}")

print(f"\nHit rate @ {K}: {found}/{len(TESTS)} = {found / len(TESTS):.0%}")