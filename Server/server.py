import os
from dotenv import load_dotenv
from uuid import uuid4
from typing import Optional, Dict, Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from langchain_core.messages import HumanMessage

from graph import support_graph
from streaming import serialize_event, serialize_interrupt


# --------------------------------------------------
# FastAPI setup
# --------------------------------------------------

load_dotenv()

app = FastAPI(title="Case Worker Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def make_event(event_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
    return {"type": event_type, "data": data}


def build_initial_state(user_message: str):
    return {
        "query": user_message,
        "messages": [HumanMessage(content=user_message)],
        "intent": None,
        "urgency": None,
        "draft_answer": None,
        "final_answer": None,
        "requires_human": False,
        "human_feedback": None,
    }


# --------------------------------------------------
# WebSocket endpoint
# --------------------------------------------------

@app.websocket("/ws/support")
async def ws_support(ws: WebSocket):
    await ws.accept()

    active_thread_id: Optional[str] = None
    active_config: Optional[Dict[str, Any]] = None

    try:
        while True:

            # --------------------------------------
            # Receive user message
            # --------------------------------------
            payload = await ws.receive_json()
            user_message = payload.get("message")
            session_id = payload.get("session_id")

            if not user_message:
                await ws.send_json(make_event("error", {"message": "Missing message"}))
                continue

            # --------------------------------------
            # Thread handling
            # --------------------------------------
            if session_id:
                active_thread_id = session_id
            else:
                active_thread_id = active_thread_id or str(uuid4())

            active_config = {"configurable": {"thread_id": active_thread_id}}

            await ws.send_json(make_event("session", {"session_id": active_thread_id}))
            await ws.send_json(make_event("run_started", {"thread_id": active_thread_id}))

            # --------------------------------------
            # Start graph execution
            # --------------------------------------
            async for event in support_graph.astream(
                build_initial_state(user_message),
                config=active_config,
                stream_mode="updates",
            ):

                # ==========================
                # INTERRUPT HANDLING
                # ==========================
                if "__interrupt__" in event:

                    await ws.send_json(
                        make_event(
                            "awaiting_human",
                            {
                                "thread_id": active_thread_id,
                                "interrupt": serialize_interrupt(event["__interrupt__"]),
                                "hint": "Send {approved: true, feedback: 'optional edit'} to resume",
                            },
                        )
                    )

                    # Wait for human response
                    approval = await ws.receive_json()

                    approved = bool(approval.get("approved"))
                    feedback = approval.get("feedback")

                    # Human rejected
                    if not approved:
                        await ws.send_json(make_event("cancelled", {"thread_id": active_thread_id}))
                        break

                    # Human edited answer
                    if feedback:
                        support_graph.update_state(
                            active_config,
                            {"human_feedback": feedback},
                            as_node="review",
                        )

                    # Resume graph
                    async for resume_event in support_graph.astream(
                        None,
                        config=active_config,
                        stream_mode="updates",
                    ):
                        await ws.send_json(make_event("update", serialize_event(resume_event)))

                    await ws.send_json(make_event("run_completed", {"thread_id": active_thread_id}))
                    break

                # ==========================
                # NORMAL UPDATE
                # ==========================
                await ws.send_json(make_event("update", serialize_event(event)))

            # --------------------------------------
            # Send final answer
            # --------------------------------------
            state = support_graph.get_state(active_config)
            final_state = state.values if state else None

            if final_state and final_state.get("final_answer"):
                await ws.send_json(
                    make_event(
                        "final",
                        {
                            "thread_id": active_thread_id,
                            "answer": final_state["final_answer"],
                        },
                    )
                )

    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        # Send a friendly error and close the socket
        try:
            await ws.send_json(make_event("error", {"message": str(e)}))
        finally:
            await ws.close()


# --------------------------------------------------
# Run
# --------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    host = os.getenv("UVICORN_HOST", "0.0.0.0")
    port = int(os.getenv("UVICORN_PORT", "8000"))

    uvicorn.run("server:app", host=host, port=port, reload=True)