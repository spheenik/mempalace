"""
Default knowledge graph backend: SQLite.

This is a deliberately thin re-export of the historical
:class:`mempalace.knowledge_graph.KnowledgeGraph` class under the
storage abstraction's name. The implementation file
``mempalace/knowledge_graph.py`` is left untouched, so this shim
introduces zero rebase friction with upstream — the only change is
that the rest of the codebase reaches the SQLite backend via
:func:`mempalace.storage.get_kg_store` instead of importing
``KnowledgeGraph`` directly.

Alternative backends (e.g. Postgres) implement the
:class:`mempalace.storage.KGStore` protocol and live in their own
modules.
"""

from ..knowledge_graph import KnowledgeGraph as SqliteKGStore

__all__ = ["SqliteKGStore"]
