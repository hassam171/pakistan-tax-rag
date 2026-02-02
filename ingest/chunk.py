import re
import os
import json


class PDFChunker:
    def __init__(self, text_dir = r'C:\rag-pakistan-tax-laws\data\texts',
                 chunk_dir= r'C:\rag-pakistan-tax-laws\data\chunks',
                 chunk_size_words=200, overlap_words=20):
        self.text_dir = text_dir
        self.chunk_dir = chunk_dir
        self.chunk_size_words = chunk_size_words
        self.overlap_words = overlap_words
        os.makedirs(self.chunk_dir, exist_ok=True)


    def _clean_text(self, text: str) -> str:
        if not text:
            return ""
        # collapse multiple spaces/tabs
        text = re.sub(r"[ \t]+", " ", text)
        # collapse multiple newlines
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _chunk_text(self, text: str) -> list:
        """
        Word-based chunking with overlap in words.
        """
        words = text.split()
        chunks = []
        start = 0
        while start < len(words):
            end = start + self.chunk_size_words
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words).strip()
            if chunk_text:
                chunks.append(chunk_text)
            # move start forward with overlap
            start = end - self.overlap_words
            if start < 0:
                start = 0
        return chunks

    def process_pdf(self, pdf_name: str, data: dict) -> tuple:
        """
        Process a single JSON file into chunks across the whole PDF, preserving overlap across pages.
        """

        # Combine all pages into one continuous text
        full_text = ""
        page_offsets = []  # to keep track of which chunk belongs to which page
        for page in data.get('pages', []):
            page_number = page.get('page_number', None)
            text = self._clean_text(page.get('pdf_text', ""))
            page_offsets.append((len(full_text), page_number))  # store start index and page number
            full_text += text + "\n"  # add newline between pages

        # Chunk the full PDF text
        all_chunks = []
        chunks = self._chunk_text(full_text)
        step = self.chunk_size_words - self.overlap_words

        for i, chunk in enumerate(chunks, 1):
            chunk_start = (i - 1) * step
            page_number = None

            for offset, pg in reversed(page_offsets):
                if chunk_start >= offset:
                    page_number = pg
                    break
            all_chunks.append({
                'pdf_name': pdf_name,
                'page_number': page_number,
                'chunk_number': i,
                'chunk_text': chunk
            })

        total_chunks = len(all_chunks)
        total_pages = len(data.get('pages', []))

        summary = {
            'pdf_name': pdf_name,
            'total_pages': total_pages,
            'total_chunks': total_chunks,
            'avg_chunks_per_page': total_chunks / total_pages if total_pages else 0
        }

        return all_chunks, summary

    def process_all_pdfs(self):
        """
        Process all JSONs in text_dir and save chunks to chunk_dir.
        """
        summaries = []
        for file_name in os.listdir(self.text_dir):
            if not file_name.lower().endswith('.json'):
                continue

            json_path = os.path.join(self.text_dir, file_name)
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Skip files that are not PDFs
            if not isinstance(data, dict) or 'pages' not in data:
                continue

            chunks, summary = self.process_pdf(file_name, data)

            # Save chunks
            output_path = os.path.join(self.chunk_dir, file_name)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(chunks, f, ensure_ascii=False, indent=2)

            summaries.append(summary)

        # Save the summaries as a JSON
        summary_path = os.path.join(self.chunk_dir, 'pdf_summaries.json')
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summaries, f, ensure_ascii=False, indent=2)

        return summaries

if __name__ == "__main__":
    chunker = PDFChunker()
    chunker.process_all_pdfs()