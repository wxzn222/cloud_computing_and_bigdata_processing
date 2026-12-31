"""Cache-key strategies and a small local HTTP query service for project 99."""
from __future__ import annotations

import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

from coursekit import intelligence


GENERATOR = "extractive"
THRESHOLD = 0.13
TOP_K = 3


def normalize_question(question: str) -> str:
    """Normalize whitespace so equivalent questions reuse the same cache entry."""
    return " ".join(str(question).split())


class BaseQuestionCache:
    """Shared cache storage and hit/miss accounting."""

    strategy = "base"

    def __init__(self) -> None:
        self._entries: dict[tuple[Any, ...], dict[str, Any]] = {}
        self.hits = 0
        self.misses = 0

    def build_key(self, question: str, role: str, generator: str,
                  source_sha256: str, index_version: str) -> tuple[Any, ...]:
        raise NotImplementedError

    def get(self, question: str, role: str, generator: str,
            source_sha256: str, index_version: str) -> dict[str, Any] | None:
        key = self.build_key(question, role, generator, source_sha256, index_version)
        value = self._entries.get(key)
        if value is None:
            self.misses += 1
            return None
        self.hits += 1
        return dict(value)

    def set(self, question: str, role: str, generator: str,
            source_sha256: str, index_version: str, payload: dict[str, Any]) -> None:
        key = self.build_key(question, role, generator, source_sha256, index_version)
        self._entries[key] = dict(payload)

    def snapshot(self) -> dict[str, Any]:
        total = self.hits + self.misses
        return {
            "strategy": self.strategy,
            "entries": len(self._entries),
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": round(self.hits / total, 4) if total else 0.0,
        }


class NaiveQuestionCache(BaseQuestionCache):
    """Key ignores data and index versions; intentionally shows stale-cache risk."""

    strategy = "naive_question_role"

    def build_key(self, question: str, role: str, generator: str,
                  source_sha256: str, index_version: str) -> tuple[Any, ...]:
        return (normalize_question(question), role, generator)


class VersionedQuestionCache(BaseQuestionCache):
    """Key includes source and index version, matching the course cache rule."""

    strategy = "versioned_source_index"

    def build_key(self, question: str, role: str, generator: str,
                  source_sha256: str, index_version: str) -> tuple[Any, ...]:
        return (
            normalize_question(question), role, generator,
            source_sha256, index_version,
        )


class QueryEngine:
    """Holds the current index and two cache policies for one controlled comparison."""

    def __init__(self, indexes: dict[str, dict[str, Any]]) -> None:
        if not indexes:
            raise ValueError("At least one index is required")
        self.indexes = indexes
        self.current_name = next(iter(indexes))
        self.index = indexes[self.current_name]
        self.caches: dict[str, BaseQuestionCache] = {
            "naive": NaiveQuestionCache(),
            "versioned": VersionedQuestionCache(),
        }

    def version_info(self) -> dict[str, Any]:
        return {
            "corpus": self.current_name,
            "source_sha256": self.index["source_sha256"],
            "index_version": self.index["index_version"],
            "active_documents": self.index["active_documents"],
            "chunks": len(self.index["chunks"]),
        }

    def switch_index(self, name: str) -> dict[str, Any]:
        if name not in self.indexes:
            raise ValueError(f"Unknown corpus version: {name}")
        self.current_name = name
        self.index = self.indexes[name]
        return self.version_info()

    def query(self, question: str, role: str = "public", policy: str = "versioned") -> dict[str, Any]:
        if policy not in self.caches:
            raise ValueError(f"Unknown cache policy: {policy}")
        if role not in {"public", "internal"}:
            raise ValueError("role must be public or internal")
        current_source = self.index["source_sha256"]
        current_index = self.index["index_version"]
        cache = self.caches[policy]
        started = time.perf_counter()
        cached = cache.get(question, role, GENERATOR, current_source, current_index)
        if cached is not None:
            payload = dict(cached)
            payload.update({
                "policy": policy,
                "cache_hit": True,
                "served_index_version": payload.get("index_version"),
                "current_index_version": current_index,
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 4),
            })
            return payload

        result = intelligence.answer(
            question, role=role, generator=GENERATOR, k=TOP_K,
            threshold=THRESHOLD, index=self.index,
        )
        core = {
            "question": result["question"],
            "role": result["role"],
            "generator": result["generator"],
            "answer": result["answer"],
            "refused": result["refused"],
            "refusal_reason": result["refusal_reason"],
            "citations": result["citations"],
            "source_sha256": result["data_version"],
            "index_version": result["index_version"],
            "threshold": result["threshold"],
        }
        cache.set(question, role, GENERATOR, current_source, current_index, core)
        return {
            **core,
            "policy": policy,
            "cache_hit": False,
            "served_index_version": core["index_version"],
            "current_index_version": current_index,
            "elapsed_ms": round((time.perf_counter() - started) * 1000, 4),
        }


class CacheHTTPServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address: tuple[str, int], engine: QueryEngine) -> None:
        super().__init__(address, QueryRequestHandler)
        self.engine = engine


class QueryRequestHandler(BaseHTTPRequestHandler):
    server_version = "Lab99CacheServer/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        value = json.loads(raw)
        if not isinstance(value, dict):
            raise ValueError("JSON body must be an object")
        return value

    def do_GET(self) -> None:
        if urlparse(self.path).path == "/health":
            self._send_json(200, {"ok": True, "service": "lab99-cache-compare",
                                  **self.server.engine.version_info()})
            return
        self._send_json(404, {"error": "not_found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            body = self._read_json()
            if path == "/query":
                result = self.server.engine.query(
                    body.get("question", ""), body.get("role", "public"),
                    body.get("policy", "versioned"),
                )
                self._send_json(200, result)
                return
            if path == "/reindex":
                info = self.server.engine.switch_index(body.get("corpus", "v2"))
                self._send_json(200, info)
                return
            self._send_json(404, {"error": "not_found"})
        except Exception as exc:
            self._send_json(400, {"error": f"{type(exc).__name__}: {exc}"})
