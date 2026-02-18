from state import AgentState


async def assemble_context(state: AgentState):
    kb = state.get("kb_docs", [])
    cases = state.get("case_memories", [])

    kb_text = "\n\n".join([f"- {d['text']} (src: {d.get('source','')})" for d in kb])
    case_text = "\n\n".join(
        [f"- {c['text']} (case: {c.get('case_id','')})" for c in cases]
    )

    context = f"""
KNOWLEDGE BASE:
{kb_text}

PAST RESOLVED CASES:
{case_text}
""".strip()

    return {"context": context}
