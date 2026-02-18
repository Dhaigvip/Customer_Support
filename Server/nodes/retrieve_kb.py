import os
import asyncio
import logging
from typing import Dict, Any

from state import AgentState
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore


logger = logging.getLogger(__name__)


async def retrieve_kb(state: AgentState) -> Dict[str, Any]:

    index_name = os.environ.get("KB_INDEX")
    namespace = os.environ.get("KB_NAMESPACE", "default")

    if not index_name:
        logger.warning("KB_INDEX not configured")
        return {"kb_docs": [], "kb_status": "no_index_configured"}

    try:
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

        vs = PineconeVectorStore.from_existing_index(
            index_name=index_name,
            embedding=embeddings,
            namespace=namespace,
        )

        docs = await asyncio.to_thread(
            vs.similarity_search,
            state["query"],
            5,
        )

        kb_docs = [
            {
                "text": d.page_content,
                "source": d.metadata.get("source", ""),
            }
            for d in docs
        ]

        return {
            "kb_docs": kb_docs,
            "kb_status": "success",
        }

    except Exception as e:
        logger.exception("KB retrieval failed")

        return {
            "kb_docs": [],
            "kb_status": "error",
            "kb_error": str(e),
        }