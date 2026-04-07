"""
Storage backend protocols.

These :class:`typing.Protocol` classes describe the contract that any
mempalace storage backend must satisfy. They deliberately mirror the
subset of the historical ``chromadb.api.Collection`` and
:class:`mempalace.knowledge_graph.KnowledgeGraph` APIs that mempalace
actually uses, so that:

1. The default backends can be very thin wrappers (no behavior change).
2. Call sites can talk to the abstraction with the exact same shapes
   they previously used against ChromaDB / the inline KG, keeping the
   patch surface in callers tiny.

Alternative backends (e.g. Postgres + pgvector for multi-host setups)
implement these protocols and are selected via
:attr:`mempalace.config.MempalaceConfig.vector_backend` /
:attr:`~mempalace.config.MempalaceConfig.kg_backend`.
"""

from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class VectorStore(Protocol):
    """Drawer storage with semantic search.

    The method shapes mirror :class:`chromadb.api.Collection` for the
    handful of methods that mempalace actually invokes. Return values
    use the same dict shapes that ChromaDB returns (``ids``,
    ``documents``, ``metadatas``, ``distances`` keyed lists), so call
    sites that previously consumed ``col.query(...)`` / ``col.get(...)``
    output need no changes.
    """

    def add(
        self,
        *,
        ids: list,
        documents: list,
        metadatas: list,
    ) -> None:
        """File new drawers. ``ids``, ``documents`` and ``metadatas`` are
        parallel lists of equal length."""
        ...

    def query(
        self,
        *,
        query_texts: list,
        n_results: int,
        where: dict = None,
        include: list = None,
    ) -> dict:
        """Semantic query. Returns the ChromaDB-shaped dict with
        ``ids``, ``documents``, ``metadatas`` and ``distances`` —
        each a list-of-lists indexed by query position."""
        ...

    def get(
        self,
        *,
        ids: list = None,
        where: dict = None,
        limit: int = None,
        offset: int = None,
        include: list = None,
    ) -> dict:
        """Metadata-only retrieval. Returns the ChromaDB-shaped dict
        with ``ids`` and the requested ``include`` keys."""
        ...

    def delete(self, *, ids: list) -> None:
        """Remove drawers by id."""
        ...

    def count(self) -> int:
        """Total number of drawers in the store."""
        ...


@runtime_checkable
class KGStore(Protocol):
    """Temporal entity-relationship graph.

    Mirrors the public surface of
    :class:`mempalace.knowledge_graph.KnowledgeGraph`. The default
    SQLite backend is the historical implementation, re-exported under
    this protocol's name; alternative backends (e.g. Postgres) can be
    swapped in without touching any caller.
    """

    def add_entity(
        self,
        name: str,
        entity_type: str = "unknown",
        properties: dict = None,
    ) -> str:
        ...

    def add_triple(
        self,
        subject: str,
        predicate: str,
        obj: str,
        valid_from: str = None,
        valid_to: str = None,
        confidence: float = 1.0,
        source_closet: str = None,
        source_file: str = None,
    ) -> str:
        ...

    def invalidate(
        self,
        subject: str,
        predicate: str,
        obj: str,
        ended: str = None,
    ) -> None:
        ...

    def query_entity(
        self,
        name: str,
        as_of: str = None,
        direction: str = "outgoing",
    ) -> list:
        ...

    def query_relationship(
        self,
        predicate: str,
        as_of: str = None,
    ) -> list:
        ...

    def timeline(self, entity_name: str = None) -> list:
        ...

    def stats(self) -> dict:
        ...
