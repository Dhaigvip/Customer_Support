import os
import asyncio
import logging
from typing import Dict, Any

from state import AgentState
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore


logger = logging.getLogger(__name__)


async def retrieve_cases(state: AgentState) -> Dict[str, Any]:

    index_name = os.environ.get("CASE_INDEX")
    namespace = os.environ.get("CASE_NAMESPACE", "resolved_cases")

    if not index_name:
        logger.warning("CASE_INDEX not configured")
        return {"case_memories": [], "case_status": "no_index_configured"}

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
            3,
        )

        case_memories = [
            {
                "text": d.page_content,
                "case_id": d.metadata.get("case_id", ""),
                "intent": d.metadata.get("intent", ""),
                "urgency": d.metadata.get("urgency", ""),
            }
            for d in docs
        ]

        return {
            "case_memories": case_memories,
            "case_status": "success",
        }

    except Exception as e:
        logger.exception("Case memory retrieval failed")

        return {
            "case_memories": [],
            "case_status": "error",
            "case_error": str(e),
        }