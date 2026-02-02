from retrieval.retrieve import VectorRetriever

def main():
    retriever = VectorRetriever()

    while True:
        query = input("\nEnter your query (or 'exit'): ")
        if query.lower() == "exit":
            break

        results = retriever.retrieve(query, top_k=3)

        print("\nTop retrieved chunks:\n")
        for i, r in enumerate(results, 1):
            print(f"[{i}] {r['pdf_name']} | Page {r['page_number']} | Score {r['score']:.3f}")
            print(r["content"][:400])
            print("-" * 80)

if __name__ == "__main__":
    main()



