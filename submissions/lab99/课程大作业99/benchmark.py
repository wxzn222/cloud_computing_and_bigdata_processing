"""Project 99 benchmark: naive cache vs versioned cache after a knowledge update."""
from __future__ import annotations

import json
import platform
import re
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any

def find_course_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if ((candidate / "coursekit").is_dir()
                and (candidate / "data" / "raw" / "documents.jsonl").is_file()):
            return candidate
    raise RuntimeError("Run this project inside the course repository so data/raw/documents.jsonl is available")


ROOT = find_course_root(Path(__file__).resolve().parent)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from coursekit import common, intelligence
from cache_policy import CacheHTTPServer, QueryEngine


REPEATS = 8
POLICIES = ("naive", "versioned")
QUERIES = [
    {
        "qid": "quota_weekly",
        "question": "每个用户每周有多少CPU推理时间？",
        "expect_v1": "120分钟",
        "expect_v2": "240分钟",
        "changed": True,
    },
    {
        "qid": "quota_minutes",
        "question": "用户配额每周有多少分钟？",
        "expect_v1": "120分钟",
        "expect_v2": "240分钟",
        "changed": True,
    },
    {
        "qid": "log_retention",
        "question": "运行日志保留多少天？",
        "expect_v1": "7天",
        "expect_v2": "14天",
        "changed": True,
    },
    {
        "qid": "cache_fields",
        "question": "回答缓存键必须包含哪些内容？",
        "expect_v1": "数据版本",
        "expect_v2": "数据版本",
        "changed": False,
    },
    {
        "qid": "cache_isolation",
        "question": "公开用户能否命中内部用户缓存？",
        "expect_v1": "不得命中",
        "expect_v2": "不得命中",
        "changed": False,
    },
]


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows),
        encoding="utf-8",
    )


def latest_document(rows: list[dict[str, Any]], doc_id: str) -> dict[str, Any]:
    candidates = [row for row in rows if row.get("doc_id") == doc_id]
    if not candidates:
        raise ValueError(f"Missing document: {doc_id}")
    latest = max(candidates, key=lambda row: int(row["version"]))
    if latest.get("status", "approved") != "approved":
        raise ValueError(f"Latest {doc_id} is not approved")
    return latest


def parse_source_facts(rows: list[dict[str, Any]]) -> dict[str, Any]:
    quota_text = latest_document(rows, "quota")["text"]
    retention_text = latest_document(rows, "retention")["text"]
    quota_match = re.search(r"每周有(\d+)分钟CPU推理时间", quota_text)
    retention_match = re.search(r"保留(\d+)天", retention_text)
    if not quota_match or not retention_match:
        raise ValueError("Cannot parse quota or retention fact from source rows")
    return {
        "quota_minutes": int(quota_match.group(1)),
        "retention_days": int(retention_match.group(1)),
        "quota_version": latest_document(rows, "quota")["version"],
        "retention_version": latest_document(rows, "retention")["version"],
    }


def post_json(port: int, path: str, payload: dict[str, Any]) -> tuple[int, dict[str, Any], float]:
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}", data=raw, method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=15) as response:
        status = response.status
        body = json.loads(response.read().decode("utf-8"))
    return status, body, (time.perf_counter() - started) * 1000


def percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return round(ordered[lower] * (1 - weight) + ordered[upper] * weight, 4)


def oracle_answers(index: dict[str, Any]) -> dict[str, str]:
    return {
        query["qid"]: intelligence.answer(
            query["question"], role="public", generator="extractive",
            k=3, threshold=0.13, index=index,
        )["answer"]
        for query in QUERIES
    }


def run_phase(port: int, phase: str, current_source_sha256: str,
              oracles: dict[str, str]) -> tuple[dict[str, dict[str, Any]], list[int]]:
    results: dict[str, dict[str, Any]] = {}
    statuses: list[int] = []
    for policy in POLICIES:
        records: list[dict[str, Any]] = []
        for query in QUERIES:
            expected = query["expect_v1"] if phase == "phase1" else query["expect_v2"]
            for repeat in range(REPEATS):
                status, body, client_ms = post_json(port, "/query", {
                    "question": query["question"],
                    "role": "public",
                    "policy": policy,
                })
                statuses.append(status)
                oracle = oracles[query["qid"]]
                answer = body.get("answer", "")
                records.append({
                    "qid": query["qid"],
                    "repeat": repeat,
                    "status": status,
                    "cache_hit": bool(body.get("cache_hit")),
                    "served_current_version": body.get("source_sha256") == current_source_sha256,
                    "stale_content": answer != oracle,
                    "correct_fact": expected in answer,
                    "server_ms": float(body.get("elapsed_ms", 0.0)),
                    "client_ms": round(client_ms, 4),
                })
        hits = [row for row in records if row["cache_hit"]]
        misses = [row for row in records if not row["cache_hit"]]
        server_ms = [row["server_ms"] for row in records]
        client_ms = [row["client_ms"] for row in records]
        results[policy] = {
            "requests": len(records),
            "cache_hits": len(hits),
            "cache_misses": len(misses),
            "cache_hit_rate": round(len(hits) / len(records), 4) if records else 0.0,
            "stale_content_returns": sum(1 for row in records if row["stale_content"]),
            "correct_fact_answers": sum(1 for row in records if row["correct_fact"]),
            "old_version_responses": sum(1 for row in records if not row["served_current_version"]),
            "server_mean_ms": round(sum(server_ms) / len(server_ms), 4) if server_ms else 0.0,
            "server_p95_ms": percentile(server_ms, 0.95),
            "client_p95_ms": percentile(client_ms, 0.95),
            "hit_server_mean_ms": round(sum(row["server_ms"] for row in hits) / len(hits), 4) if hits else 0.0,
            "miss_server_mean_ms": round(sum(row["server_ms"] for row in misses) / len(misses), 4) if misses else 0.0,
        }
    return results, statuses


def main() -> int:
    base_rows = read_jsonl(ROOT / "data" / "raw" / "documents.jsonl")
    v2_rows = [*base_rows,
        {
            "doc_id": "quota",
            "title": "模拟服务用户配额",
            "version": 3,
            "visibility": "public",
            "status": "approved",
            "text": "模拟服务的用户配额：每个用户每周有240分钟CPU推理时间。配额在周一零点重置，超出配额的任务进入等待队列。",
        },
        {
            "doc_id": "retention",
            "title": "运行日志保留",
            "version": 2,
            "visibility": "public",
            "status": "approved",
            "text": "运行日志保留14天。日志记录请求编号、耗时、状态和模型版本，不记录用户完整问题与密钥。排错使用匿名请求编号关联日志。",
        },
    ]
    facts_v1 = parse_source_facts(base_rows)
    facts_v2 = parse_source_facts(v2_rows)

    with tempfile.TemporaryDirectory(prefix="lab99-cache-") as directory:
        work = Path(directory)
        v1_source, v2_source = work / "documents_v1.jsonl", work / "documents_v2.jsonl"
        write_jsonl(v1_source, base_rows)
        write_jsonl(v2_source, v2_rows)
        index_v1 = intelligence.build_index(
            source=v1_source, index_path=work / "index_v1.json", mode="lexical",
        )
        index_v2 = intelligence.build_index(
            source=v2_source, index_path=work / "index_v2.json", mode="lexical",
        )
        if index_v1["source_sha256"] == index_v2["source_sha256"]:
            raise RuntimeError("The two corpora must have different source hashes")
        if index_v1["index_version"] == index_v2["index_version"]:
            raise RuntimeError("The two indexes must have different versions")

        oracle_v1 = oracle_answers(index_v1)
        oracle_v2 = oracle_answers(index_v2)
        for query in QUERIES:
            if query["expect_v1"] not in oracle_v1[query["qid"]]:
                raise RuntimeError(f"Oracle v1 does not contain expected fact: {query['qid']}")
            if query["expect_v2"] not in oracle_v2[query["qid"]]:
                raise RuntimeError(f"Oracle v2 does not contain expected fact: {query['qid']}")

        engine = QueryEngine({"v1": index_v1, "v2": index_v2})
        server = CacheHTTPServer(("127.0.0.1", 0), engine)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        port = server.server_address[1]
        try:
            phase1, statuses1 = run_phase(port, "phase1", index_v1["source_sha256"], oracle_v1)
            status_reindex, reindex_info, reindex_client_ms = post_json(port, "/reindex", {"corpus": "v2"})
            phase2, statuses2 = run_phase(port, "phase2", index_v2["source_sha256"], oracle_v2)
            status_public, public_role, _ = post_json(port, "/query", {
                "question": "内部维护窗口是什么时候？",
                "role": "public",
                "policy": "versioned",
            })
            status_internal, internal_role, _ = post_json(port, "/query", {
                "question": "内部维护窗口是什么时候？",
                "role": "internal",
                "policy": "versioned",
            })
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    all_statuses = statuses1 + [status_reindex] + statuses2 + [status_public, status_internal]
    role_isolated = (
        status_public == 200 and status_internal == 200
        and bool(public_role.get("refused"))
        and not bool(internal_role.get("refused"))
        and "周日03:00" in internal_role.get("answer", "")
        and public_role.get("answer") != internal_role.get("answer")
    )
    verification = {
        "source_facts_v1": facts_v1,
        "source_facts_v2": facts_v2,
        "source_oracle_match": (
            facts_v1["quota_minutes"] == 120 and facts_v2["quota_minutes"] == 240
            and facts_v1["retention_days"] == 7 and facts_v2["retention_days"] == 14
        ),
        "fresh_oracle_answers_contain_expected": True,
        "all_http_status_200": all(status == 200 for status in all_statuses),
        "versioned_never_returns_stale_content": phase2["versioned"]["stale_content_returns"] == 0,
        "versioned_all_correct_after_update": phase2["versioned"]["correct_fact_answers"] == len(QUERIES) * REPEATS,
        "naive_reproduces_stale_content": phase2["naive"]["stale_content_returns"] > 0,
        "role_isolation_verified": role_isolated,
    }
    if not all(verification.values()):
        raise RuntimeError(f"Verification failed: {verification}")

    details = {
        "project": "课程大作业99：知识库更新后的缓存策略对照",
        "student_id": common.require_identity(),
        "experiment_id": "99",
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "http": "127.0.0.1 ephemeral port, stdlib ThreadingHTTPServer",
            "retrieval": "coursekit lexical + extractive, k=3, threshold=0.13",
            "repeats_per_query": REPEATS,
            "queries": len(QUERIES),
            "requests_per_policy_per_phase": len(QUERIES) * REPEATS,
        },
        "corpus": {
            "v1": {
                "source_sha256": index_v1["source_sha256"],
                "index_version": index_v1["index_version"],
                "active_documents": index_v1["active_documents"],
                "quota_minutes": facts_v1["quota_minutes"],
                "retention_days": facts_v1["retention_days"],
            },
            "v2": {
                "source_sha256": index_v2["source_sha256"],
                "index_version": index_v2["index_version"],
                "active_documents": index_v2["active_documents"],
                "quota_minutes": facts_v2["quota_minutes"],
                "retention_days": facts_v2["retention_days"],
            },
            "update": "append quota v3 (120→240 minutes) and retention v2 (7→14 days)",
            "isolation": "both corpora are temporary copies; data/raw and data/indexes are unchanged",
        },
        "workload": {
            "queries": QUERIES,
            "phase1": "v1: warm cache then repeat 8 times per query for each policy",
            "phase2": "after HTTP /reindex to v2: repeat the same 8 times per query",
        },
        "phase1": phase1,
        "reindex": {
            "status": status_reindex,
            "client_ms": round(reindex_client_ms, 4),
            "response": reindex_info,
        },
        "phase2": phase2,
        "verification": verification,
        "conclusion": (
            "After the knowledge update, naive cache returns stale content for changed facts, "
            "while versioned cache invalidates automatically and returns current facts. "
            "The cost is one recomputation per query after the source/index version changes."
        ),
    }
    details_path = ROOT / "outputs" / "lab99" / "comparison_details.json"
    common.write_json(details_path, details)

    print("=== Project 99: versioned cache comparison ===")
    print(f"student=2410311411 project=99 queries={len(QUERIES)} repeats={REPEATS} requests_per_policy_per_phase={len(QUERIES) * REPEATS}")
    print(f"v1: quota={facts_v1['quota_minutes']}min retention={facts_v1['retention_days']}d source={index_v1['source_sha256'][:12]} index={index_v1['index_version'][:12]}")
    print(f"v2: quota={facts_v2['quota_minutes']}min retention={facts_v2['retention_days']}d source={index_v2['source_sha256'][:12]} index={index_v2['index_version'][:12]}")
    for phase_name, phase in (("phase1-v1", phase1), ("phase2-v2", phase2)):
        for policy in POLICIES:
            row = phase[policy]
            print(
                f"{phase_name} {policy:9s}: hits={row['cache_hits']}/{row['requests']} "
                f"misses={row['cache_misses']} stale={row['stale_content_returns']} "
                f"correct={row['correct_fact_answers']}/{row['requests']} "
                f"server_p95={row['server_p95_ms']}ms http_p95={row['client_p95_ms']}ms"
            )
    print(f"reindex: status={status_reindex} corpus={reindex_info.get('corpus')} client_ms={round(reindex_client_ms, 4)}")
    print(
        "verification: "
        f"http_200={verification['all_http_status_200']} "
        f"source_oracle={verification['source_oracle_match']} "
        f"versioned_no_stale={verification['versioned_never_returns_stale_content']} "
        f"naive_stale={verification['naive_reproduces_stale_content']} "
        f"role_isolation={verification['role_isolation_verified']}"
    )
    print(f"details: {details_path.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
