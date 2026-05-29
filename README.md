# Aftersales Agent Hub

Production-grade multi-agent customer-service backend powered by **LangGraph** + **LangChain ReAct** + **FastAPI**.

## Architecture

```
User → FastAPI / Discord / CLI
          ↓
   LangGraph Supervisor (4 nodes)
   memory_lookup → router → dispatch → aggregate
          ↓
   Specialist Agents (5)
   ticket | order | return | logistics | faq
          ↓
   Tools → SQLite (async) + ChromaDB (vector KB)
```

## 5 Agents

| Agent | Domain | Key tools |
|-------|--------|-----------|
| **ticket** | Support tickets | create, list, close, escalate |
| **order** | Order lookup | get_order, list_by_customer |
| **return** | RMA workflow | create_rma, approve, reject |
| **logistics** | Shipping & tracking | track_shipment, estimate_delivery |
| **faq** | Knowledge base | vector search, article CRUD |

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Minimal .env
echo "OPENAI_API_KEY=sk-..." > .env

python main.py   # → http://localhost:8000/docs
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /api/v1/health | Health check |
| POST | /api/v1/chat | Chat with assistant |
| POST | /api/v1/memory/reset | Clear user memory |

## CLI

```bash
python cli.py chat "Where is my package TRK123?"
python cli.py health
```

## Discord Bot

Set `DISCORD_TOKEN` in `.env`; the bot starts automatically with the HTTP server.

## Docker

```bash
docker compose up --build
```

## Tests

```bash
pytest --tb=short -q
```

## License

MIT
