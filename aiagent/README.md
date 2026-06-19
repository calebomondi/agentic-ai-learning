# AI Agent

A CLI chatbot that answers questions about code by using Gemini function calling to explore the filesystem, read files, and run code.

## Setup

1. Copy `.env.example` to `.env` and add your `GEMINI_API_KEY`
2. Install dependencies: `uv sync`
3. Run: `uv run main.py "your question"`

## Model Selection

Edit `main.py` line 46 to change the model.

### Gemini 3.5 Flash (default)

Model name: `gemini-3.5-flash`

Requires `google-genai` SDK >= 1.50.0 because Gemini 3 models enforce `thought_signature` on function call parts. Older SDKs will get a `400 INVALID_ARGUMENT` error.

### Gemini 2.5 Flash

Model name: `gemini-2.5-flash-preview-05-06`

Does **not** require `thought_signature` (it's optional for the 2.5 series), so older SDK versions work fine. Also has a separate free-tier quota pool from 3.5 Flash.

## Rate Limits

Free tier is limited (~20 requests/day for 3.5 Flash). On `429 RESOURCE_EXHAUSTED`, wait for the `retryDelay` returned in the error response before retrying.
