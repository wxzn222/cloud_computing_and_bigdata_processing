"""可选输入。生成相同业务事件的正常、含重发两份日志，只用 Python 标准库。"""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


def generate(directory, count, retries, seed):
    if count < 1 or not 0 <= retries <= count:
        raise ValueError("事件数须为正，重发条数应在 0 到事件数之间。")
    directory.mkdir(parents=True, exist_ok=True)
    normal = directory / "normal.jsonl"
    replay = directory / "replay.jsonl"
    if normal.exists() or replay.exists():
        raise FileExistsError("目标文件已存在，请用 --out 选择一个新目录。")

    rng = random.Random(seed)
    start = datetime(2026, 3, 1, tzinfo=timezone.utc)
    retry_ids = set(rng.sample(range(count), retries))
    delayed = []
    with normal.open("x", encoding="utf-8", newline="\n") as source, \
            replay.open("x", encoding="utf-8", newline="\n") as retried:
        for i in range(count):
            event = {
                "event_id": f"evt-{i:08d}",
                "event_time": (start + timedelta(seconds=5 * i)).isoformat(),
                "service": rng.choices(["assistant", "search", "batch"], [7, 2, 1])[0],
                "input_tokens": rng.randint(20, 1800),
                "latency_ms": rng.randint(80, 4000),
                "status": "error" if i % 25 == 0 else "ok",
            }
            line = json.dumps(event, separators=(",", ":")) + "\n"
            source.write(line)
            retried.write(line)
            if i in retry_ids:
                delayed.append(line)
        rng.shuffle(delayed)
        retried.writelines(delayed)
    print(f"{normal}　{count} 条原始事件")
    print(f"{replay}　相同事件，末尾另有 {retries} 条原样重发")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("sample-logs"))
    parser.add_argument("--rows", type=int, default=20000)
    parser.add_argument("--retries", type=int, default=100)
    parser.add_argument("--seed", type=int, default=99)
    args = parser.parse_args()
    generate(args.out, args.rows, args.retries, args.seed)
