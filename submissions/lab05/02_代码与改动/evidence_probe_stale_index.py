from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from coursekit.intelligence import SOURCE, StaleIndexError, build_index, validate_index


with TemporaryDirectory(prefix="bdp05-") as folder:
    source = Path(folder) / "documents.jsonl"
    target = Path(folder) / "index.json"
    source.write_bytes(SOURCE.read_bytes())
    old = build_index(source, target)
    source.write_text(source.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    try:
        validate_index(source, target)
    except StaleIndexError as error:
        print("EXPECTED_FAILURE", error)
    new = build_index(source, target)
    print("old_index_version=", old["index_version"])
    print("new_index_version=", new["index_version"])
    print("version_changed=", old["index_version"] != new["index_version"])
    print("source_sha256_changed=", old["source_sha256"] != new["source_sha256"])
