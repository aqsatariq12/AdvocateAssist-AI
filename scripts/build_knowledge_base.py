
from pathlib import Path

from agno.knowledge.knowledge import Knowledge
from agno.knowledge.reader.text_reader import TextReader
from agno.knowledge.chunking.document import DocumentChunking
from agno.knowledge.embedder.ollama import OllamaEmbedder
from agno.vectordb.pgvector import PgVector
import os
from dotenv import load_dotenv

load_dotenv()

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "extracted" / "constitution_text.txt"

# PostgreSQL connection
DB_URL = os.getenv("DB_URL")
if not DB_URL:
    raise ValueError("DB_URL is missing. Check your .env file.")

def build_knowledge_base():

    if not INPUT_FILE.exists():
        print("Constitution text file not found!")
        return

    # Create Agno knowledge base
    knowledge = Knowledge(
        vector_db=PgVector(
            table_name="pakistan_constitution",
            db_url=DB_URL,
            embedder=OllamaEmbedder(
                id="nomic-embed-text:latest",
                dimensions=768,
                host=os.getenv("OLLAMA_URL", "http://localhost:11434"),
            ),
        )
    )

    # Document metadata
    metadata = {
        "source": "constitution_of_pakistan",
        "document_type": "constitution",
        "country": "Pakistan",
        "year": 1973,
        "category": "constitutional_law",
        "language": "English",
    }

    # Read, chunk, embed and insert the document
    knowledge.insert(
        name="Constitution of Pakistan",
        path=INPUT_FILE,
        metadata=metadata,
        reader=TextReader(
            chunking_strategy=DocumentChunking(
                chunk_size=2000,
                overlap=200,
            )
        ),
    )

    print("Knowledge base created successfully!")
    print("Constitution embedded and stored in PostgreSQL.")


if __name__ == "__main__":
    build_knowledge_base()