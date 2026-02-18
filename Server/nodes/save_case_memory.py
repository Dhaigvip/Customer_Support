import os
import asyncio
import logging
from uuid import uuid4
from typing import Dict, Any

from state import AgentState
from models.case_memory import CaseMemory
from llm import llm

from langchain_openai import OpenAIEmbeddings
from langchain_core.messages import SystemMessage, HumanMessage

from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore


logger = logging.getLogger(__name__)


async def save_case_memory(state: AgentState) -> Dict[str, Any]:

    index_name = os.environ.get("CASE_INDEX")
    namespace = os.environ.get("CASE_NAMESPACE", "resolved_cases")

    if not index_name:
        logger.warning("CASE_INDEX not configured")
        return {}

    try:
        # 1️⃣ Validate Pinecone index exists
        pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])
        existing_indexes = [i["name"] for i in pc.list_indexes()]

        if index_name not in existing_indexes:
            logger.error(f"Index {index_name} does not exist")
            return {"case_save_error": "index_not_found"}

        # 2️⃣ Generate structured summary
        structured_llm = llm.with_structured_output(CaseMemory)

        summary_prompt = """
Create a structured resolved support case.

Extract:
- problem
- resolution
- intent
- urgency
Keep concise.
"""

        result: CaseMemory = await structured_llm.ainvoke([
            SystemMessage(content=summary_prompt),
            HumanMessage(content=f"""
User Question:
{state["query"]}

Final Answer:
{state["final_answer"]}
""")
        ])

        case_text = f"""
Problem: {result.problem}
Resolution: {result.resolution}
Intent: {result.intent}
Urgency: {result.urgency}
""".strip()

        # 3️⃣ Create embeddings
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

        vs = PineconeVectorStore.from_existing_index(
            index_name=index_name,
            embedding=embeddings,
            namespace=namespace,
        )

        # 4️⃣ Write to Pinecone safely (in thread)
        await asyncio.wait_for(
            asyncio.to_thread(
                vs.add_texts,
                [case_text],
                [{
                    "case_id": str(uuid4()),
                    "intent": result.intent,
                    "urgency": result.urgency,
                }]
            ),
            timeout=15  # prevents hanging forever
        )

        logger.info("Case memory saved successfully")

        return {}

    except asyncio.TimeoutError:
        logger.error("Pinecone write timed out")
        return {"case_save_error": "timeout"}

    except Exception as e:
        logger.exception("Failed to save case memory")
        return {"case_save_error": str(e)}