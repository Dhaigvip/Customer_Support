Setup:
- Create a `.env` file in this folder with:
	- `OPENAI_API_KEY=...`
	- `PINECONE_API_KEY=...`
	- `KB_INDEX=...` (Pinecone index for knowledge base)
	- `CASE_INDEX=...` (Pinecone index for case memories)

Run:
```bash
# Windows PowerShell (uses the workspace venv)
& ".venv/Scripts/python.exe" -m uvicorn server:app --reload
```

Then in another terminal:

```bash
# Windows PowerShell
& ".venv/Scripts/python.exe" test_client.py
```