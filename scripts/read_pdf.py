
from pathlib import Path
from agno.knowledge.reader.pdf_reader import PDFReader

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

PDF_PATH = BASE_DIR / "data" / "raw" / "constitution_of_pakistan.pdf"
OUTPUT_PATH = BASE_DIR / "data" / "extracted" / "constitution_text.txt"


def read_constitution():

    # Check PDF
    if not PDF_PATH.exists():
        print("Constitution PDF not found!")
        return

    # Create Agno PDF Reader
    reader = PDFReader(split_on_pages=True)

    # Read PDF
    documents = reader.read(str(PDF_PATH))

    # Combine extracted page text
    extracted_text = []

    for index, document in enumerate(documents, start=1):
        extracted_text.append(
            f"\n\n--- PAGE {index} ---\n\n{document.content}"
        )

    full_text = "".join(extracted_text)

    # Save extracted text
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(full_text, encoding="utf-8")

    print("PDF reading completed!")
    print("Total pages extracted:", len(documents))
    print("Total characters:", len(full_text))
    print("Saved to:", OUTPUT_PATH)

    print("\nTEXT PREVIEW:\n")
    print(full_text[:2000])


if __name__ == "__main__":
    read_constitution()