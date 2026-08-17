from langchain_community.document_loaders import PyPDFLoader

class PdfParser:
    def __init__(self, pdf_file_path):
        self.pdf_file_path = pdf_file_path
        
    def load_pdf_file(self):
        try:
            loader = PyPDFLoader(self.pdf_file_path)
            documents = loader.load()
            if not documents:
                return {"message": "Unable to find the documents"}, 400
            resume_text = "\n".join(
                document.page_content
                for document in documents)
            if not resume_text.strip():
                return {"message": "No text could be extracted from the PDF."}, 200
            return resume_text
        except Exception as e:
            return {"message": f"Error occurred while loading the document: {str(e)}"}, 200
    