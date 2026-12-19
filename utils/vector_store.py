import chromadb
import uuid

from rank_bm25 import BM25Okapi


client = chromadb.PersistentClient(
    path="vectorstore"
)

collection = client.get_or_create_collection(
    name="research_papers"
)


# ==================================
# STORE EMBEDDINGS
# ==================================

def store_embeddings(
        chunks,
        embeddings,
        user_id
):

    ids = []
    documents = []
    metadatas = []

    for chunk in chunks:

        ids.append(
            str(uuid.uuid4())
        )

        documents.append(
            chunk["text"]
        )

        metadatas.append(
            {
                "page_number": chunk["page_number"],

                "file_name": chunk["file_name"],

                "session": chunk["session"],

                "user_id": user_id
            }
        )

    if not documents:
        return

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )


# ==================================
# HYBRID RETRIEVAL
# ==================================

def retrieve_relevant_chunks(
        query,
        query_embedding,
        session_name,
        user_id,
        top_k=20
):

    user_filter = {
        "$and": [
            {
                "session": session_name
            },
            {
                "user_id": user_id
            }
        ]
    }


    # -------------------------
    # Dense Search
    # -------------------------

    dense_results = collection.query(

        query_embeddings=[
            query_embedding.tolist()
        ],

        n_results=top_k,

        where=user_filter
    )

    dense_documents = (
        dense_results["documents"][0]
    )

    dense_metadatas = (
        dense_results["metadatas"][0]
    )


    # -------------------------
    # BM25 Search
    # -------------------------

    all_docs = collection.get(
        where=user_filter
    )

    corpus = all_docs["documents"]

    corpus_metadatas = all_docs["metadatas"]

    tokenized_corpus = [
        doc.split()
        for doc in corpus
    ]

    bm25_documents = []

    if corpus:

        bm25 = BM25Okapi(
            tokenized_corpus
        )

        tokenized_query = query.split()

        scores = bm25.get_scores(
            tokenized_query
        )

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )[:20]

        for idx in ranked_indices:

            bm25_documents.append(
                corpus[idx]
            )


    # -------------------------
    # Metadata Mapping
    # -------------------------

    metadata_map = {}

    for doc, meta in zip(
        corpus,
        corpus_metadatas
    ):

        metadata_map[doc] = meta


    # -------------------------
    # Hybrid Merge
    # -------------------------

    final_documents = list(
        dict.fromkeys(
            dense_documents + bm25_documents
        )
    )


    return {
        "documents": final_documents,
        "metadata_map": metadata_map
    }