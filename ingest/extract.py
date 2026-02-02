import fitz
import os
import json

class PDFExtractor:
    ## Def class
    def __init__(self,pdf_dir = r'C:\rag-pakistan-tax-laws\data\pdfs',
                 text_dir = r'C:\rag-pakistan-tax-laws\data\texts'):
        self.pdf_dir = pdf_dir
        self.text_dir = text_dir
        os.makedirs(self.text_dir, exist_ok=True)

    ## Extract data from each PDF File
    def extract_text_from_pdf(self, pdf_file):

        pdf_path = os.path.join(self.pdf_dir, pdf_file)
        text_path = os.path.join(self.text_dir, pdf_file.replace('.pdf', '.json'))
        pages_data = []
        skiped_pages = []

        with fitz.open(pdf_path) as doc:
            meta_data = doc.metadata
            pages_total = len(doc)
            for page_no, page in enumerate(doc):
                page_txt = page.get_text().strip()
                if page_txt:
                    pages_data.append({'page_number' : page_no+1,
                                   'pdf_text' : page_txt})
                else:
                    skiped_pages.append(page_no + 1)

        output_data = {'metadata': meta_data, 'pages' : pages_data}

        with open(text_path, 'w',  encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)

        pdf_summary = {'pdf_file' : pdf_file,
                       'json_path': text_path,
                       'pages_total': pages_total,
                       'pages_extracted': len(pages_data),
                       'pages_skipped': len(skiped_pages),
                       'skipped_page_numbers': skiped_pages
                       }

        return pdf_summary

    ## Extract All PDF Files
    def full_data(self):
        summary_list = []
        for pdf_file in os.listdir(self.pdf_dir):
            if pdf_file.lower().endswith(".pdf"):
                pdf_summary  = self.extract_text_from_pdf(pdf_file)
                summary_list.append(pdf_summary)

        summary_path = os.path.join(self.text_dir, "extraction_summary.json")

        with open(summary_path, 'w', encoding="utf-8") as f:
            json.dump(summary_list, f, ensure_ascii=False, indent=2)
        return summary_list


if __name__ == "__main__":
    extractor = PDFExtractor()
    extractor.full_data()








