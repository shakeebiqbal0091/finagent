import os
import json
from pathlib import Path
from chromadb import Chroma  # pyright: ignore[reportMissingImports]
from chromadb.defaults import default_config  # pyright: ignore[reportMissingImports]
from chromadb.config import Client  # pyright: ignore[reportMissingImports]
from chromadb.ingestion import SimpleIngestor  # pyright: ignore[reportMissingImports]
from chromadb.ingestion.utils import split_text_into_chunks  # pyright: ignore[reportMissingImports]
from chromadb.utils.text_processing import preprocess_text  # pyright: ignore[reportMissingImports]


class KnowledgeBaseIngestor:
    """Class for ingesting knowledge base documents into ChromaDB"""

    def __init__(self, chromadb_path: str = "knowledge_base"):
        self.chromadb_path = chromadb_path
        self.client = None
        self.collection = None

    def setup_chromadb(self):
        """Setup ChromaDB client and collection"""
        if not os.path.exists(self.chromadb_path):
            os.makedirs(self.chromadb_path)

        self.client = Chroma(Client(path=self.chromadb_path))
        self.collection = self.client.get_collection("finagent_knowledge")

    def load_documents(self, knowledge_dir: str = "knowledge") -> list[dict]:
        """Load documents from knowledge directory"""
        documents = []
        knowledge_path = Path(knowledge_dir)

        if not knowledge_path.exists():
            print(f"Knowledge directory {knowledge_dir} does not exist")
            return documents

        for doc_path in knowledge_path.glob("*.md"):
            with open(doc_path, 'r', encoding='utf-8') as file:
                content = file.read()
                documents.append({
                    "path": str(doc_path),
                    "content": content,
                    "metadata": {
                        "source": doc_path.name,
                        "type": "markdown"
                    }
                })

        return documents

    def ingest_documents(self, documents: list[dict]):
        """Ingest documents into ChromaDB"""
        if not documents:
            print("No documents to ingest")
            return

        print(f"Ingesting {len(documents)} documents into ChromaDB...")

        # Split documents into chunks
        chunks = []
        for doc in documents:
            text_chunks = split_text_into_chunks(
                doc["content"],
                chunk_size=1000,
                chunk_overlap=200
            )
            for i, chunk in enumerate(text_chunks):
                chunks.append({
                    "text": chunk,
                    "metadata": {
                        "source": doc["metadata"]["source"],
                        "chunk_id": i,
                        "source_path": doc["path"]
                    }
                })

        # Ingest chunks
        ingestor = SimpleIngestor(self.client, self.collection)
        ingestor.ingest(chunks)

        print(f"Successfully ingested {len(chunks)} chunks into ChromaDB")

    def search(self, query: str, n_results: int = 5) -> list[dict]:
        """Search the knowledge base"""
        if not self.collection:
            raise ValueError("ChromaDB collection not initialized")

        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )

        return results


if __name__ == "__main__":
    ingestor = KnowledgeBaseIngestor()
    ingestor.setup_chromadb()

    # Load and ingest documents
    documents = ingestor.load_documents("knowledge")
    ingestor.ingest_documents(documents)

    print("Knowledge base ingestion complete!")
    print("You can now search the knowledge base using the search method.")