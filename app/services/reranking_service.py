from sentence_transformers import CrossEncoder

# Load the pretrained reranking model once
reranker_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank_chunks(
    question: str,
    retrieved_chunks: list,
    top_k: int = 5,
):
    if not retrieved_chunks:
        return []

    # Prepare question-document pairs
    pairs = [
        (question, chunk.chunk_text)
        for chunk, filename, rrf_score in retrieved_chunks]

    # Calculate relevance scores
    scores = reranker_model.predict(pairs)

    # Combine chunks with their new scores
    reranked_results = []

    for result, score in zip(retrieved_chunks, scores):
        chunk, filename, rrf_score = result

        reranked_results.append((chunk, filename, float(score)))

    # Sort by cross-encoder relevance score
    reranked_results.sort(
        key=lambda item: item[2],
        reverse=True,
    )

    return reranked_results[:top_k]