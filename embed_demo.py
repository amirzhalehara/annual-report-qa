import math
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

embed = DefaultEmbeddingFunction()      # a small AI model that turns text into numbers

sentences = [
    "SAP's revenue grew strongly in 2025.",
    "The company's sales increased a lot last year.",
    "The cat is sleeping on the sofa.",
]
vectors = embed(sentences)              # one list of numbers per sentence

print(f"Each sentence became {len(vectors[0])} numbers")
print("First 5 numbers of sentence 1:", [round(float(x), 3) for x in vectors[0][:5]])


def similarity(a, b):
    """Cosine similarity: 1.0 = same meaning, around 0 = unrelated."""
    dot = sum(x * y for x, y in zip(a, b))
    length_a = math.sqrt(sum(x * x for x in a))
    length_b = math.sqrt(sum(y * y for y in b))
    return dot / (length_a * length_b)


print("Sentence 1 vs 2 (same meaning, different words):", round(similarity(vectors[0], vectors[1]), 2))
print("Sentence 1 vs 3 (unrelated):", round(similarity(vectors[0], vectors[2]), 2))