"""Start Mem0 with a separately configured OpenAI-compatible embedder."""

from __future__ import annotations

import os
from copy import deepcopy
from typing import Any

import server_state


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} must be configured")
    return value


def _embedding_dimensions() -> int:
    raw_value = os.environ.get("MEM0_EMBEDDING_DIMS", "1024")
    try:
        dimensions = int(raw_value)
    except ValueError as exc:
        raise RuntimeError("MEM0_EMBEDDING_DIMS must be an integer") from exc
    if dimensions <= 0:
        raise RuntimeError("MEM0_EMBEDDING_DIMS must be positive")
    return dimensions


_initialize_state = server_state.initialize_state


def _initialize_with_embedder(config: dict[str, Any]) -> None:
    configured = deepcopy(config)
    configured["embedder"] = {
        "provider": "openai",
        "config": {
            "api_key": _required_env("MEM0_EMBEDDER_API_KEY"),
            "openai_base_url": _required_env("MEM0_EMBEDDER_BASE_URL"),
            "model": _required_env("MEM0_DEFAULT_EMBEDDER_MODEL"),
        },
    }
    configured["vector_store"]["config"]["embedding_model_dims"] = _embedding_dimensions()
    _initialize_state(configured)


server_state.initialize_state = _initialize_with_embedder

import main  # noqa: E402  # Import after replacing the initialization hook.
import uvicorn  # noqa: E402


if __name__ == "__main__":
    uvicorn.run(main.app, host="0.0.0.0", port=8000)
