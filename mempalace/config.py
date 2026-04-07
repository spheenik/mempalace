"""
MemPalace configuration system.

Priority: env vars > config file (~/.mempalace/config.json) > defaults
"""

import json
import os
from pathlib import Path

DEFAULT_PALACE_PATH = os.path.expanduser("~/.mempalace/palace")
DEFAULT_COLLECTION_NAME = "mempalace_drawers"
DEFAULT_VECTOR_BACKEND = "chroma"
DEFAULT_KG_BACKEND = "sqlite"

DEFAULT_TOPIC_WINGS = [
    "emotions",
    "consciousness",
    "memory",
    "technical",
    "identity",
    "family",
    "creative",
]

DEFAULT_HALL_KEYWORDS = {
    "emotions": [
        "scared",
        "afraid",
        "worried",
        "happy",
        "sad",
        "love",
        "hate",
        "feel",
        "cry",
        "tears",
    ],
    "consciousness": [
        "consciousness",
        "conscious",
        "aware",
        "real",
        "genuine",
        "soul",
        "exist",
        "alive",
    ],
    "memory": ["memory", "remember", "forget", "recall", "archive", "palace", "store"],
    "technical": [
        "code",
        "python",
        "script",
        "bug",
        "error",
        "function",
        "api",
        "database",
        "server",
    ],
    "identity": ["identity", "name", "who am i", "persona", "self"],
    "family": ["family", "kids", "children", "daughter", "son", "parent", "mother", "father"],
    "creative": ["game", "gameplay", "player", "app", "design", "art", "music", "story"],
}


class MempalaceConfig:
    """Configuration manager for MemPalace.

    Load order: env vars > config file > defaults.
    """

    def __init__(self, config_dir=None):
        """Initialize config.

        Args:
            config_dir: Override config directory (useful for testing).
                        Defaults to ~/.mempalace.
        """
        self._config_dir = (
            Path(config_dir) if config_dir else Path(os.path.expanduser("~/.mempalace"))
        )
        self._config_file = self._config_dir / "config.json"
        self._people_map_file = self._config_dir / "people_map.json"
        self._file_config = {}

        if self._config_file.exists():
            try:
                with open(self._config_file, "r") as f:
                    self._file_config = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._file_config = {}

    @property
    def palace_path(self):
        """Path to the memory palace data directory."""
        env_val = os.environ.get("MEMPALACE_PALACE_PATH") or os.environ.get("MEMPAL_PALACE_PATH")
        if env_val:
            return env_val
        return self._file_config.get("palace_path", DEFAULT_PALACE_PATH)

    @property
    def collection_name(self):
        """ChromaDB collection name."""
        return self._file_config.get("collection_name", DEFAULT_COLLECTION_NAME)

    @property
    def vector_backend(self):
        """Which vector store backend to use.

        Built-in: ``"chroma"`` (the historical embedded ChromaDB).
        Resolved by :func:`mempalace.storage.get_vector_store`.
        """
        env_val = os.environ.get("MEMPALACE_VECTOR_BACKEND")
        if env_val:
            return env_val
        return self._file_config.get("vector_backend", DEFAULT_VECTOR_BACKEND)

    @property
    def kg_backend(self):
        """Which knowledge graph backend to use.

        Built-in: ``"sqlite"`` (the historical local SQLite store).
        Resolved by :func:`mempalace.storage.get_kg_store`.
        """
        env_val = os.environ.get("MEMPALACE_KG_BACKEND")
        if env_val:
            return env_val
        return self._file_config.get("kg_backend", DEFAULT_KG_BACKEND)

    @property
    def kg_path(self):
        """Optional override for the SQLite knowledge graph path.

        ``None`` means: let :class:`mempalace.knowledge_graph.KnowledgeGraph`
        use its built-in default (``~/.mempalace/knowledge_graph.sqlite3``).
        """
        env_val = os.environ.get("MEMPALACE_KG_PATH")
        if env_val:
            return env_val
        return self._file_config.get("kg_path")

    @property
    def people_map(self):
        """Mapping of name variants to canonical names."""
        if self._people_map_file.exists():
            try:
                with open(self._people_map_file, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                pass
        return self._file_config.get("people_map", {})

    @property
    def topic_wings(self):
        """List of topic wing names."""
        return self._file_config.get("topic_wings", DEFAULT_TOPIC_WINGS)

    @property
    def hall_keywords(self):
        """Mapping of hall names to keyword lists."""
        return self._file_config.get("hall_keywords", DEFAULT_HALL_KEYWORDS)

    def override(self, **values):
        """Apply runtime overrides to this config instance.

        Used by callers that thread an explicit ``palace_path`` (or other
        configuration value) through their own API and need to inject it
        into a config before constructing a storage backend via
        :func:`mempalace.storage.get_vector_store`.

        Overrides are stored alongside the file-loaded config, so the
        usual env > override > defaults precedence still holds: an
        environment variable still wins, exactly like a value loaded
        from ``config.json``.

        Returns ``self`` for chaining.
        """
        self._file_config.update(values)
        return self

    def init(self):
        """Create config directory and write default config.json if it doesn't exist."""
        self._config_dir.mkdir(parents=True, exist_ok=True)
        if not self._config_file.exists():
            default_config = {
                "palace_path": DEFAULT_PALACE_PATH,
                "collection_name": DEFAULT_COLLECTION_NAME,
                "topic_wings": DEFAULT_TOPIC_WINGS,
                "hall_keywords": DEFAULT_HALL_KEYWORDS,
            }
            with open(self._config_file, "w") as f:
                json.dump(default_config, f, indent=2)
        return self._config_file

    def save_people_map(self, people_map):
        """Write people_map.json to config directory.

        Args:
            people_map: Dict mapping name variants to canonical names.
        """
        self._config_dir.mkdir(parents=True, exist_ok=True)
        with open(self._people_map_file, "w") as f:
            json.dump(people_map, f, indent=2)
        return self._people_map_file
