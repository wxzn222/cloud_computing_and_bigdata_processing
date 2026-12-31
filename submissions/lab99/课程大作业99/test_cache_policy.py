"""Unit tests for the two cache-key strategies and index switching."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for candidate in (ROOT, *ROOT.parents):
    if (candidate / "coursekit").is_dir():
        ROOT = candidate
        break
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import cache_policy
from cache_policy import (
    NaiveQuestionCache,
    QueryEngine,
    VersionedQuestionCache,
    normalize_question,
)


def fake_index(version: str, answer: str) -> dict:
    return {
        "source_sha256": f"source-{version}",
        "index_version": f"index-{version}",
        "active_documents": 1,
        "chunks": [{"chunk_id": f"doc@v{version}"}],
        "answer": answer,
    }


class CachePolicyTests(unittest.TestCase):
    def test_normalization_collapses_whitespace(self) -> None:
        self.assertEqual(normalize_question("  每周   有多少分钟？ "), "每周 有多少分钟？")

    def test_naive_key_ignores_versions(self) -> None:
        cache = NaiveQuestionCache()
        first = cache.build_key("问题", "public", "extractive", "source-v1", "index-v1")
        second = cache.build_key("  问题 ", "public", "extractive", "source-v2", "index-v2")
        self.assertEqual(first, second)

    def test_versioned_key_changes_on_source_or_index_version(self) -> None:
        cache = VersionedQuestionCache()
        base = cache.build_key("问题", "public", "extractive", "source-v1", "index-v1")
        source_changed = cache.build_key("问题", "public", "extractive", "source-v2", "index-v1")
        index_changed = cache.build_key("问题", "public", "extractive", "source-v1", "index-v2")
        self.assertNotEqual(base, source_changed)
        self.assertNotEqual(base, index_changed)

    def test_role_is_part_of_both_keys(self) -> None:
        for cache in (NaiveQuestionCache(), VersionedQuestionCache()):
            public = cache.build_key("问题", "public", "extractive", "s", "i")
            internal = cache.build_key("问题", "internal", "extractive", "s", "i")
            self.assertNotEqual(public, internal)

    def test_engine_shows_stale_naive_and_fresh_versioned_after_switch(self) -> None:
        original = cache_policy.intelligence.answer

        def fake_answer(question, role="public", generator="extractive", k=3,
                        threshold=0.13, index=None):
            return {
                "question": question,
                "role": role,
                "generator": generator,
                "answer": index["answer"],
                "refused": False,
                "refusal_reason": None,
                "citations": [],
                "data_version": index["source_sha256"],
                "index_version": index["index_version"],
                "threshold": threshold,
            }

        cache_policy.intelligence.answer = fake_answer
        try:
            engine = QueryEngine({
                "v1": fake_index("v1", "120分钟"),
                "v2": fake_index("v2", "240分钟"),
            })
            self.assertEqual(engine.query("配额？", policy="naive")["answer"], "120分钟")
            self.assertEqual(engine.query("配额？", policy="versioned")["answer"], "120分钟")
            engine.switch_index("v2")
            stale = engine.query("配额？", policy="naive")
            fresh = engine.query("配额？", policy="versioned")
            self.assertTrue(stale["cache_hit"])
            self.assertEqual(stale["answer"], "120分钟")
            self.assertNotEqual(stale["served_index_version"], stale["current_index_version"])
            self.assertFalse(fresh["cache_hit"])
            self.assertEqual(fresh["answer"], "240分钟")
        finally:
            cache_policy.intelligence.answer = original


if __name__ == "__main__":
    unittest.main(verbosity=2)
