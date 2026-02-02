import os
import json
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np


class Embedding:
    def __init__(self, model_name= "all-MiniLM-L6-v2",
                 chunk_dir = r'C:\rag-pakistan-tax-laws\data\chunks',
                 vector_dir = r"C:\rag-pakistan-tax-laws\vector_store"):
        self.chunk_dir = chunk_dir
        self.model_name = model_name
        self.vector_dir = vector_dir
        os.makedirs(self.vector_dir, exist_ok=True)
        self.index_path = os.path.join(self.vector_dir, "faiss.index")
        self.meta_path = os.path.join(self.vector_dir, "metadata.json")

    def load_all_chunks(self):
        texts = []
        metadata = []

        for file_name in os.listdir(self.chunk_dir):
            if not file_name.lower().endswith('.json'):
                continue
            if file_name == "pdf_summaries.json":
                continue

            chunk_path = os.path.join(self.chunk_dir, file_name)
            with open(chunk_path, 'r', encoding='utf-8') as f:
                chunks = json.load(f)

            for chunk in chunks:
                text = chunk.get("chunk_text", "").strip()
                if not text:
                    continue

                texts.append(text)
                metadata.append({
                    "pdf_name": chunk.get("pdf_name"),
                    "page_number": chunk.get("page_number"),
                    "chunk_number": chunk.get("chunk_number"),
                })

        return texts, metadata

    def build_vector_store(self):
        texts, metadata = self.load_all_chunks()

        model = SentenceTransformer(self.model_name)

        embeddings = model.encode(
            texts,
            batch_size=32,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)
        index.add(embeddings)


        faiss.write_index(index, self.index_path)

        # Save metadata
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

if __name__ == "__main__":
    emb = Embedding()
    emb.build_vector_store()