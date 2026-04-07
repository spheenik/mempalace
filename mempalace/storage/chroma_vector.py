"""
Default vector store backend: embedded ChromaDB.

This is the historical, single-host palace storage that mempalace has
always shipped with. It is a thin wrapper around
:class:`chromadb.PersistentClient` and the ``mempalace_drawers``
collection — the wrapper exists only so call sites can talk to the
:class:`mempalace.storage.VectorStore` protocol instead of constructing
a ChromaDB client inline.

Behavior is identical to the previous inline usage:

- Same persistent path (``config.palace_path``).
- Same collection name (``config.collection_name``).
- Same default embedding function (whatever ChromaDB picks for a
  collection created without an explicit embedding function — currently
  ``all-MiniLM-L6-v2`` via ``sentence-transformers``).
- Same error semantics: opening a non-existent palace without
  ``create=True`` raises, exactly like ``client.get_collection`` did
  before.
"""

import os

import chromadb


class ChromaVectorStore:
    """Embedded ChromaDB-backed :class:`VectorStore`.

    The store is opened lazily by :meth:`open`, called from the
    :func:`mempalace.storage.get_vector_store` factory immediately
    after construction. This keeps the "open or fail" point in one
    well-defined place that callers can wrap with their preferred
    error handling.
    """

    def __init__(self, palace_path: str, collection_name: str = "mempalace_drawers"):
        self._palace_path = palace_path
        self._collection_name = collection_name
        self._client = None
        self._collection = None

    @property
    def palace_path(self) -> str:
        return self._palace_path

    @property
    def collection_name(self) -> str:
        return self._collection_name

    def open(self, *, create: bool = False) -> "ChromaVectorStore":
        """Open the underlying ChromaDB collection.

        ``create=True`` mirrors ``get_or_create_collection`` and is
        used by writers (miners, MCP add). ``create=False`` mirrors
        ``get_collection`` and is used by readers, where a missing
        palace should raise immediately.
        """
        os.makedirs(self._palace_path, exist_ok=True)
        self._client = chromadb.PersistentClient(path=self._palace_path)
        if create:
            self._collection = self._client.get_or_create_collection(self._collection_name)
        else:
            self._collection = self._client.get_collection(self._collection_name)
        return self

    # ── VectorStore protocol ─────────────────────────────────────────

    def add(self, *, ids, documents, metadatas):
        self._collection.add(ids=ids, documents=documents, metadatas=metadatas)

    def query(self, *, query_texts, n_results, where=None, include=None):
        kwargs = {"query_texts": query_texts, "n_results": n_results}
        if where is not None:
            kwargs["where"] = where
        if include is not None:
            kwargs["include"] = include
        return self._collection.query(**kwargs)

    def get(self, *, ids=None, where=None, limit=None, offset=None, include=None):
        kwargs = {}
        if ids is not None:
            kwargs["ids"] = ids
        if where is not None:
            kwargs["where"] = where
        if limit is not None:
            kwargs["limit"] = limit
        if offset is not None:
            kwargs["offset"] = offset
        if include is not None:
            kwargs["include"] = include
        return self._collection.get(**kwargs)

    def delete(self, *, ids):
        self._collection.delete(ids=ids)

    def count(self) -> int:
        return self._collection.count()
