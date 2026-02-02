import os
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


class VectorRetriever:
    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        chunk_dir: str = r"C:\rag-pakistan-tax-laws\data\chunks",
        vector_dir: str = r"C:\rag-pakistan-tax-laws\vector_store",
    ):
        self.chunk_dir = chunk_dir
        self.vector_dir = vector_dir

        self.index_path = os.path.join(vector_dir, "faiss.index")
        self.meta_path = os.path.join(vector_dir, "metadata.json")

        # Load embedding model (same as embed.py)
        self.model = SentenceTransformer(model_name)

        # Load FAISS index
        self.index = faiss.read_index(self.index_path)

        # Load metadata
        with open(self.meta_path, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

    def _load_chunk_text(self, pdf_name: str, chunk_number: int) -> str:
        """
        Given pdf_name and chunk_number, load the correct chunk_text
        from data/chunks/<pdf_name>.
        """
        chunk_file_path = os.path.join(self.chunk_dir, pdf_name)

        if not os.path.exists(chunk_file_path):
            return ""

        with open(chunk_file_path, "r", encoding="utf-8") as f:
            chunks = json.load(f)

        for chunk in chunks:
            if chunk.get("chunk_number") == chunk_number:
                return chunk.get("chunk_text", "").strip()

        return ""

    def retrieve(self, query: str, top_k: int = 5) -> list:
        """
        Perform similarity search and return top-k relevant chunks.
        """

        # 1. Embed user query
        query_vector = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        # 2. FAISS similarity search
        scores, indices = self.index.search(query_vector, top_k)

        results = []

        # 3. Resolve FAISS indices and read metadata  and chunk text
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.metadata):
                continue

            meta = self.metadata[idx]

            pdf_name = meta.get("pdf_name")
            page_number = meta.get("page_number")
            chunk_number = meta.get("chunk_number")

            chunk_text = self._load_chunk_text(pdf_name, chunk_number)

            if not chunk_text:
                continue

            results.append({
                "content": chunk_text,
                "pdf_name": pdf_name,
                "page_number": page_number,
                "chunk_number": chunk_number,
                "score": float(score)
            })

        return results


if __name__ == "__main__":
    retriever = VectorRetriever()
    query = "What is the sales tax on services in 2025?"
    hits = retriever.retrieve(query, top_k=5)
