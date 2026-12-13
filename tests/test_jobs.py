import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from real_studio.jobs import batch, stage
from real_studio.plan import validate


def test_parallel_and_corruption(edit, tmp_path):
    path = tmp_path / "plan"
    path.write_text(json.dumps(edit))
    rev = validate(path)["revision"]
    with ThreadPoolExecutor(2) as pool:
        rows = list(pool.map(lambda _: batch([rev], "prepare")[0], range(2)))
    assert sorted(r["analysis"]["reused"] for r in rows) == [False, True]
    old = rows[0]
    audio = Path(next(iter(old["analysis"]["files"])))
    audio.write_text("broken")
    rebuilt = batch([rev], "prepare")[0]
    assert not rebuilt["analysis"]["reused"]
    edit["style"]["size"] = 91
    edit["parent"] = rev
    path.write_text(json.dumps(edit))
    updated = batch([validate(path)["revision"]], "prepare")[0]
    assert updated["picture"]["reused"] and updated["analysis"]["reused"]
    assert not updated["text"]["reused"]


@pytest.mark.parametrize("error", [KeyboardInterrupt(), OSError(28, "full disk")])
def test_cancel_and_resume(room, tmp_path, error):
    def fail():
        raise error

    log = tmp_path / "log"
    with pytest.raises(type(error)):
        stage("key", "test", fail, {}, log)
    assert json.loads(log.read_bytes())["test"]["status"] in ("failed", "cancelled")
    out = tmp_path / "out"
    out.write_text("verified")
    assert stage("key", "test", lambda: [out], {}, log)["status"] == "done"
    assert stage("key", "test", fail, {}, log)["status"] == "done"
