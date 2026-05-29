"""FAQ / Knowledge-base tools: vector search + article CRUD."""
from __future__ import annotations

import uuid

from langchain_core.tools import tool
from sqlalchemy import select

from database import KBArticle, get_session
from memory import long_term_memory


KB_USER_KEY = "__kb_global__"


@tool
async def search_kb(query: str, k: int = 3) -> str:
    """Search the knowledge base for relevant FAQ articles."""
    results = long_term_memory.search(user_key=KB_USER_KEY, query=query, k=k)
    if not results:
        return "No relevant FAQ articles found."
    return "\n---\n".join(results)


@tool
async def add_kb_article(title: str, content: str, tags: str = "") -> str:
    """Add a new article to the knowledge base (admin tool)."""
    aid = f"KB-{uuid.uuid4().hex[:10]}"
    async with get_session() as s:
        s.add(KBArticle(id=aid, title=title, content=content, tags=tags))
        await s.commit()
    long_term_memory.remember(
        user_key=KB_USER_KEY,
        doc_id=aid,
        text=f"[{title}] {content}",
        meta={"tags": tags},
    )
    return f"Article {aid} added: {title}"


@tool
async def list_kb_articles(limit: int = 10) -> str:
    """List recent KB articles."""
    async with get_session() as s:
        stmt = select(KBArticle).limit(limit)
        rows = (await s.execute(stmt)).scalars().all()
    if not rows:
        return "Knowledge base is empty."
    return "\n".join(f"- {a.id}: {a.title} (tags: {a.tags})" for a in rows)


FAQ_TOOLS = [search_kb, add_kb_article, list_kb_articles]
