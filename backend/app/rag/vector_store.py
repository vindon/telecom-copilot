"""Vector store abstraction with Pinecone (prod) + Chroma (dev) support."""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from app.config import settings
from app.rag.chunker import chunk_business_object


class BaseVectorStore:
    def upsert(self, chunks: List[Dict[str, Any]]) -> None:
        raise NotImplementedError

    def search(self, query: str, top_k: int = 8, filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        raise NotImplementedError

    def delete_all(self) -> None:
        raise NotImplementedError


class ChromaVectorStore(BaseVectorStore):
    """Local dev vector store. Requires chromadb."""

    def __init__(self, persist_dir: Optional[str] = None):
        import chromadb
        from chromadb.utils import embedding_functions

        self.persist_dir = persist_dir or settings.chroma_persist_dir
        os.makedirs(self.persist_dir, exist_ok=True)
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = self.client.get_or_create_collection(
            name="telecom_copilot",
            embedding_function=embedding_functions.OpenAIEmbeddingFunction(
                api_key=settings.openai_api_key or os.getenv("OPENAI_API_KEY"),
                model_name="text-embedding-3-small",
            ),
        )

    def upsert(self, chunks: List[Dict[str, Any]]) -> None:
        if not chunks:
            return
        ids = [c["id"] for c in chunks]
        documents = [c["content"] for c in chunks]
        metadatas = [
            {
                "type": c["type"],
                "carrier": c["carrier"],
                "source_url": c.get("source_url", ""),
                **{k: str(v) for k, v in c.get("metadata", {}).items()},
            }
            for c in chunks
        ]
        self.collection.upsert(ids=ids, documents=documents, metadatas=metadatas)

    def search(self, query: str, top_k: int = 8, filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        where = None
        if filters:
            where = {k: v for k, v in filters.items() if v is not None}
        res = self.collection.query(
            query_texts=[query],
            n_results=top_k,
            where=where or None,
        )
        out = []
        for i in range(len(res["ids"][0])):
            out.append(
                {
                    "id": res["ids"][0][i],
                    "content": res["documents"][0][i],
                    "metadata": res["metadatas"][0][i] if res["metadatas"] else {},
                    "score": (res["distances"][0][i] if res.get("distances") else 0.0),
                }
            )
        return out

    def delete_all(self) -> None:
        try:
            self.client.delete_collection("telecom_copilot")
            self.collection = self.client.get_or_create_collection(
                name="telecom_copilot",
                embedding_function=self.collection._embedding_function,
            )
        except Exception:
            pass


class PineconeVectorStore(BaseVectorStore):
    """Production vector store. Requires pinecone-client + index pre-created."""

    def __init__(self):
        from pinecone import Pinecone, ServerlessSpec

        self.pc = Pinecone(api_key=settings.pinecone_api_key)
        self.index_name = settings.pinecone_index_name
        if self.index_name not in [i["name"] for i in self.pc.list_indexes()]:
            self.pc.create_index(
                name=self.index_name,
                dimension=1536,
                metric="cosine",
                spec=ServerlessSpec(cloud="aws", region=settings.pinecone_environment.split("-")[0]),
            )
        self.index = self.pc.Index(self.index_name)

    def upsert(self, chunks: List[Dict[str, Any]]) -> None:
        # In real code we would batch embed + upsert
        # For skeleton we assume external embedding pipeline or langchain
        raise NotImplementedError("Production Pinecone upsert should use LangChain Pinecone or direct with embeddings.")

    def search(self, query: str, top_k: int = 8, filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        raise NotImplementedError("Use LangChain retriever in production for hybrid + rerank.")

    def delete_all(self) -> None:
        self.index.delete(delete_all=True)


def get_vector_store() -> BaseVectorStore:
    if settings.vector_db == "pinecone":
        return PineconeVectorStore()
    return ChromaVectorStore()
