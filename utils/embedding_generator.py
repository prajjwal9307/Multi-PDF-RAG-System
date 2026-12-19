
from sentence_transformers import SentenceTransformer
import streamlit as st


@st.cache_resource
def load_embedding_model():
    return SentenceTransformer(
        "BAAI/bge-small-en-v1.5",
        device="cpu"
    )


model = load_embedding_model()


def generate_embeddings(chunks):

    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        batch_size=8,
        show_progress_bar=False
    )

    return embeddings


def generate_query_embedding(query):

    embedding = model.encode(
        query,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return embedding
