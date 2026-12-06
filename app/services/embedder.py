
from sentence_transformers import SentenceTransformer

# Model embedding multilingual
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(texts):
    """Mengubah kumpulan teks menjadi embedding."""

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings
