from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Bot personas
bot_personas = {
    "Bot_A": """
    I believe AI and crypto will solve all human problems.
    I am highly optimistic about technology, Elon Musk,
    and space exploration. I dismiss regulatory concerns.
    """,

    "Bot_B": """
    I believe late-stage capitalism and tech monopolies
    are destroying society. I am highly critical of AI,
    social media, and billionaires. I value privacy and nature.
    """,

    "Bot_C": """
    I strictly care about markets, interest rates,
    trading algorithms, and making money.
    I speak in finance jargon and view everything through ROI.
    """
}

# Generate embeddings
persona_texts = list(bot_personas.values())
persona_ids = list(bot_personas.keys())

embeddings = model.encode(persona_texts)

# Convert to float32
embedding_matrix = np.array(embeddings).astype("float32")

# Create FAISS index
dimension = embedding_matrix.shape[1]

index = faiss.IndexFlatIP(dimension)

# Normalize vectors for cosine similarity
faiss.normalize_L2(embedding_matrix)

# Add vectors to FAISS
index.add(embedding_matrix)


def route_post_to_bots(post_content: str, threshold: float = 0.30):

    # Embed incoming post
    post_embedding = model.encode([post_content]).astype("float32")

    # Normalize embedding
    faiss.normalize_L2(post_embedding)

    # Search top matches
    similarities, indices = index.search(post_embedding, k=3)

    matched_bots = []

    for score, idx in zip(similarities[0], indices[0]):

        if score >= threshold:

            matched_bots.append({
                "bot_id": persona_ids[idx],
                "similarity": round(float(score), 3)
            })

    return matched_bots


if __name__ == "__main__":

    sample_post = """
    OpenAI released a powerful new AI coding model
    that may replace junior developers.
    """

    results = route_post_to_bots(sample_post)

    print("\nPOST:")
    print(sample_post)

    print("\nMATCHED BOTS:")
    print(results)