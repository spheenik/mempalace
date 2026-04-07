"""
mempalace.storage — pluggable storage backends.

Two storage abstractions are exposed:

- :class:`VectorStore` — drawer storage with semantic search. The historical
  default is an embedded ChromaDB collection at ``config.palace_path``.
- :class:`KGStore` — temporal entity-relationship graph. The historical
  default is the SQLite-backed :class:`KnowledgeGraph` at
  ``~/.mempalace/knowledge_graph.sqlite3``.

The default backends are bit-for-bit equivalent to the previous inline
implementations. Alternative backends (for example a Postgres + pgvector
backend used by multi-host deployments) can be selected via
``MempalaceConfig.vector_backend`` / ``kg_backend`` without touching any
call site.
"""

from .base import KGStore, VectorStore
from .chroma_vector import ChromaVectorStore
from .sqlite_kg import SqliteKGStore


def get_vector_store(config=None, *, create: bool = False) -> VectorStore:
    """Construct the configured vector store backend.

    Parameters
    ----------
    config:
        A :class:`mempalace.config.MempalaceConfig` instance, or ``None`` to
        load the default configuration.
    create:
        If ``True``, the underlying collection is created when missing
        (used by miners and write-side MCP tools). If ``False`` (the
        default), opening fails when no palace exists yet — matching the
        historical "fail loudly on read against a missing palace" behavior.

    Returns
    -------
    VectorStore
        A ready-to-use store. Errors during open are raised, exactly like
        the previous inline ``chromadb.PersistentClient`` construction —
        callers wrap this in their own try/except as before.
    """
    from ..config import MempalaceConfig

    config = config or MempalaceConfig()
    backend = getattr(config, "vector_backend", None) or "chroma"

    if backend == "chroma":
        store = ChromaVectorStore(
            palace_path=config.palace_path,
            collection_name=config.collection_name,
        )
        store.open(create=create)
        return store

    raise ValueError(
        f"Unknown vector_backend: {backend!r}. "
        f"Built-in backends: 'chroma'. "
        f"Third-party backends can be plugged in by subclassing VectorStore."
    )


def get_kg_store(config=None) -> KGStore:
    """Construct the configured knowledge graph backend.

    Parameters
    ----------
    config:
        A :class:`mempalace.config.MempalaceConfig` instance, or ``None`` to
        load the default configuration.
    """
    from ..config import MempalaceConfig

    config = config or MempalaceConfig()
    backend = getattr(config, "kg_backend", None) or "sqlite"

    if backend == "sqlite":
        kg_path = getattr(config, "kg_path", None)
        return SqliteKGStore(db_path=kg_path)

    raise ValueError(
        f"Unknown kg_backend: {backend!r}. "
        f"Built-in backends: 'sqlite'."
    )


__all__ = [
    "VectorStore",
    "KGStore",
    "ChromaVectorStore",
    "SqliteKGStore",
    "get_vector_store",
    "get_kg_store",
]
