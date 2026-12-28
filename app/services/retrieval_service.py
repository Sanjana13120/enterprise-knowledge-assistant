from sqlalchemy.orm import Session

from app.services.embedding_service import generate_embeddings
from app.repositories.retrieval_repository import search_similar_chunks,  search_keyword_chunks
from app.services.reranking_service import rerank_chunks

def reciprocal_rank_fusion(vector_results, keyword_results, k: int = 60):
    fused_scores = {}
    chunk_data = {}

    for rank, result in enumerate(vector_results, start=1):
        chunk, filename, distance = result
        chunk_id = chunk.id

        fused_scores[chunk_id] = (fused_scores.get(chunk_id, 0) + 1 / (k + rank))
        chunk_data[chunk_id] = (chunk, filename)

    for rank, result in enumerate(keyword_results, start=1):
        chunk, filename, relevance = result
        chunk_id = chunk.id

        fused_scores[chunk_id] = (fused_scores.get(chunk_id, 0) + 1 / (k + rank))
        chunk_data[chunk_id] = (chunk, filename)

    ranked_chunks = sorted(
        fused_scores.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    return [
        (chunk_data[chunk_id][0], chunk_data[chunk_id][1], score)
        for chunk_id, score in ranked_chunks
    ]

def deduplicate_chunks(retrieved_chunks: list):
    unique_chunks = []
    seen_content = set()

    for chunk, filename, score in retrieved_chunks:
        normalized_content = " ".join(
            chunk.chunk_text.split()
        ).strip().lower()

        if normalized_content in seen_content:
            continue

        seen_content.add(normalized_content)
        unique_chunks.append((chunk, filename, score))

    return unique_chunks

def retrieve_relevant_chunks(
    db: Session,
    query: str,
    top_k: int = 5,
    candidate_k: int = 20,
):
    query_embeddings = generate_embeddings([query])
    query_embedding = query_embeddings[0]

    vector_results = search_similar_chunks(
        db=db,
        query_embedding=query_embedding,
        top_k=candidate_k,
    )

    keyword_results = search_keyword_chunks(
        db=db,
        query=query,
        top_k=candidate_k,
    )

    fused_results = reciprocal_rank_fusion(
        vector_results=vector_results,
        keyword_results=keyword_results,
    )

    unique_chunks = deduplicate_chunks(fused_results)

    reranked_results = rerank_chunks(
        question=query,
        retrieved_chunks=unique_chunks,
        top_k=top_k,
    )

    return reranked_results