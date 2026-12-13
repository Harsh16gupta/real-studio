import os

import pytest

from real_studio import stock
from real_studio.catalog import asset


@pytest.mark.parametrize("provider", ["pixabay", "pexels"])
def test_selection(provider, clip, room, monkeypatch):
    monkeypatch.setenv(provider.upper() + "_API_KEY", "secret-marker")
    url = f"https://{provider}.com/test/1/?token=secret-marker"
    dim = dict(width=300, height=400)
    payload = dict(
        hits=[dict(id=1, pageURL=url, user="Creator", duration=3, videos=dict(large=dim))],
        videos=[dict(id=1, url=url, user=dict(name="Creator"), duration=3, **dim)],
    )
    monkeypatch.setattr(stock, "request", lambda *args: (200, payload))
    rows = stock.stock(provider, "wave", "shore")
    assert len(rows) == 1 and "secret-marker" not in str(rows)
    monkeypatch.setattr(stock, "request", lambda *args: (429, None))
    assert not stock.stock(provider, "wave", "shore", seconds=4)
    item = stock.stock(provider, "wave", "shore", pick="1", file=clip)
    assert not asset(item["id"])["approved"]
    path = next((room / "cache/stock").glob("*"))
    os.utime(path, (0, 0))
    with pytest.raises(ValueError):
        stock.stock(provider, "wave", "shore")


@pytest.mark.parametrize(
    "status,data", [(401, None), (429, None), (200, {}), (200, {"hits": []})]
)
def test_failures(status, data, room, monkeypatch):
    monkeypatch.setenv("PIXABAY_API_KEY", "sensitive-marker")
    monkeypatch.setattr(stock, "request", lambda *args: (status, data))
    if data:
        assert stock.stock("pixabay", "test", "brief") == []
    else:
        with pytest.raises(ValueError) as exc:
            stock.stock("pixabay", "test", "brief")
        assert "sensitive-marker" not in str(exc.value)
