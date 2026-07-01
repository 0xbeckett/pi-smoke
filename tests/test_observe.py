import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import observe as observe_module
from observe import observe


def test_observe_writes_two_observations_round_trip(tmp_path, monkeypatch):
    log_path = tmp_path / "observations.log"
    monkeypatch.setattr(observe_module, "LOG_PATH", log_path)

    first = observe("started", user="alice", status="ok")
    second = observe("finished", count=2, status="done")

    lines = log_path.read_text(encoding="utf-8").splitlines()
    records = [json.loads(line) for line in lines]

    assert len(records) == 2
    assert records == [first, second]
    assert records[0]["event"] == "started"
    assert records[0]["user"] == "alice"
    assert records[0]["status"] == "ok"
    assert records[1]["event"] == "finished"
    assert records[1]["count"] == 2
    assert records[1]["status"] == "done"

    for record in records:
        assert record["timestamp"]
        parsed = datetime.fromisoformat(record["timestamp"])
        assert parsed.tzinfo is not None
