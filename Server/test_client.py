import asyncio
import json
import websockets


URL = "ws://localhost:8000/ws/support"


async def run():
    async with websockets.connect(URL) as ws:
        print("Connected")

        # send user question
        await ws.send(
            json.dumps({"message": "My payment failed but money got deducted"})
        )

        while True:
            msg = await ws.recv()
            data = json.loads(msg)

            print("\nEVENT:", data["type"])
            print(json.dumps(data["data"], indent=2))

            # When agent pauses for human
            if data["type"] == "awaiting_human":
                print("\n--- HUMAN REVIEW REQUIRED ---")

                # simulate agent supervisor approval
                await ws.send(
                    json.dumps(
                        {
                            "approved": True,
                            "feedback": "Ask for transaction ID and inform refund happens within 24 hours.",
                        }
                    )
                )


asyncio.run(run())
