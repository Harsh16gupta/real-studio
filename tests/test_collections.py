import json

import pytest

from real_studio.collections import Allocation, Request, Take, allocate, assemble
from real_studio.contracts import Brief, Hook, SongMap
from real_studio.drafts import produce
from real_studio.plan import fingerprint


def test_owner_allocations(room):
    song = SongMap(
        version=2, master="a", digest="a" * 64, rate=48000, samples=1000000, analysis="test"
    )
    hooks = [
        Hook(
            version=2,
            song=song.revision,
            start=a,
            end=a + 93017,
            mode="owner",
            reason="fixture",
        )
        for a in (13, 201042, 396701, 656092, 883399)
    ]
    for hook in hooks:
        hook.save()

    def resolve(collection, variation):
        i = int(collection, 16)
        hook = hooks[i // 8]
        brief = Brief(
            version=2,
            hook=hook.revision,
            variation=variation,
            premise=f"story {i}",
            opening="a",
            turn="b",
            ending="c",
            type_intent="hold",
        )
        return (
            None,
            dict(source=None, video=fingerprint(i), scene=brief.revision),
            song,
            hook,
            brief,
        )

    takes = [Take(collection=f"{i:032x}", variation="eclipse") for i in range(40)]
    first = Allocation(hook=hooks[0].revision, count=8)
    spec = Request(version=2, allocations=[first], candidates=takes)
    order = allocate(spec, resolve)
    assert len(order.items) == 8 and {i.start for i in order.items} == {13}
    second = Allocation(hook=hooks[1].revision, count=3, reason="owner split")
    split = Request(
        version=2,
        allocations=[first.model_copy(update=dict(count=7)), second],
        candidates=takes,
    )
    assert [r.start for r in allocate(split, resolve).items] == [13] * 7 + [201042] * 3
    with pytest.raises(ValueError):
        Request(
            version=2,
            allocations=[first, second.model_copy(update=dict(reason=""))],
            candidates=takes,
        )
    takes[0].rejected = True
    assert allocate(
        Request(version=2, allocations=[first], candidates=takes), resolve
    ).gaps == ((first.hook, 1),)


def test_assemble(edit, tmp_path):
    result = produce(edit["music"], 3, 66153)
    take = dict(collection=result["folder"].name, variation="eclipse")
    request = tmp_path / "order.json"
    request.write_text(
        json.dumps(
            dict(
                version=2,
                allocations=[dict(hook=result["hook"], count=2)],
                candidates=[take, take],
            )
        )
    )
    order = assemble(request)
    assert order["selected"] == 1 and order["gaps"] == ((result["hook"], 1),)
    assert order["skipped"][0][2] == "duplicate premise or artifact"
    assert assemble(request) == order
