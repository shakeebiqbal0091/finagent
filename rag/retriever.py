import os
from chromadb import Chroma  # pyright: ignore[reportMissingImports]
from chromadb.defaults import default_config  # pyright: ignore[reportMissingImports]
from chromadb.config import Client  # pyright: ignore[reportMissingImports]
from chromadb.ingestion import SimpleIngestor  # pyright: ignore[reportMissingImports]
from chromadb.ingestion.utils import split_text_into_chunks  # pyright: ignore[reportMissingImports]
from chromadb.utils.text_processing import preprocess_text  # pyright: ignore[reportMissingImports]
import numpy as np
from typing import List, Dict, Any


class KnowledgeBaseRetriever:
    """Class for retrieving information from ChromaDB knowledge base"""

    def __init__(self, chromadb_path: str = "knowledge_base"):
        self.chromadb_path = chromadb_path
        self.client = None
        self.collection = None

    def setup_chromadb(self):
        """Setup ChromaDB client and collection"""
        if not os.path.exists(self.chromadb_path):
            raise FileNotFoundError(f"ChromaDB path {self.chromadb_path} does not exist")

        self.client = Chroma(Client(path=self.chromadb_path))
        self.collection = self.client.get_collection("finagent_knowledge")

    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search the knowledge base"""
        if not self.collection:
            raise ValueError("ChromaDB collection not initialized")

        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )

        # Format results
        formatted_results = []
        for result in results:
            chunk = result["documents"][0]
            formatted_results.append({
                "source": chunk["metadata"]["source"],
                "content": chunk["text"],
                "score": result["scores"][0],
                "metadata": chunk["metadata"]
            })

        return formatted_results

    def get_relevant_documents(self, query: str, n_results: int = 5) -> List[str]:
        """Get relevant document contents"""
        results = self.search(query, n_results)
        return [result["content"] for result in results]

    def generate_answer(self, query: str, n_results: int = 5) -> str:
        """Generate an answer using RAG"""
        documents = self.get_relevant_documents(query, n_results)

        if not documents:
            return "I couldn't find relevant information in the knowledge base."

        # Combine documents and generate answer
        combined_content = "\n\n".join(documents)
        answer = f"Based on the knowledge base, here's what I found:\n\n{combined_content}"

        return answer


# Create a retriever instance for use in the advisor agent
knowledge_retriever = KnowledgeBaseRetriever()
knowledge_retriever.setup_chromadb()