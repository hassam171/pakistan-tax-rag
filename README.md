# Pakistan Legal RAG

A Retrieval-Augmented Generation (RAG) pipeline for Pakistani legal documents (e.g., Finance Act, Income Tax Act).

## Project Overview

This project implements an end-to-end semantic search pipeline:

PDFs → Text Extraction → Chunking → Embeddings → FAISS Vector Search

The current version focuses on **retrieval correctness and system architecture**. 
Answer generation and prompt orchestration will be added in later iterations.

## Architecture

- `ingest/` – PDF extraction and chunking
- `embedding/` – Chunk embeddings and FAISS index creation
- `retrieval/` – Semantic similarity search
- `data/` – Input and intermediate data (not versioned)
- `vector_store/` – FAISS index and metadata (not versioned)

## Current Status

- ✅ PDF ingestion
- ✅ Chunk-based embeddings
- ✅ FAISS similarity retrieval
- 🚧 Chunking quality under refinement
- 🚧 Answer generation (planned)

## Tech Stack

- SentenceTransformers
- FAISS
- PyMuPDF
- Python

## Future Work

- Improved legal-aware chunking
- Reranking
- Citation-aware answer generation
- LangChain-based orchestration
