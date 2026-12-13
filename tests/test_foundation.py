import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_style_defaults_are_complete():
    styles = tomllib.loads((ROOT / "configs/styles.toml").read_text())
    assert set(styles) == {"midnight", "cinematic", "nature", "kinetic", "relatable-pov"}
    for style in styles.values():
        for color in ("text", "accent"):
            assert re.fullmatch("#[0-9A-F]{6}", style[color])
        assert 0 < style["anchor_y"] < 1 and style["size_px"] > 0
        assert all(style[k] for k in ("motion", "transition", "font", "grade", "pacing"))


def test_internal_links():
    pages = [ROOT / "README.md", ROOT / "AGENTS.md"]
    for group in ("specs", "docs", "prompts", ".agents/skills"):
        pages.extend((ROOT / group).rglob("*.md"))
    for page in pages:
        for link in re.findall(r"\]\(([^)]+)\)", page.read_text()):
            if "://" not in link:
                assert (page.parent / link.split("#")[0]).is_file(), (page, link)


def test_spec_index_covers_every_file_and_has_ordered_dependencies():
    folder = ROOT / "specs"
    index = (folder / "README.md").read_text()
    rows = re.findall(
        r"^\| \[(\d{3})\]\(([^)]+)\) \| [^|]+ \| ([^|]+) \| ([^|]+) \|$", index, re.M
    )
    files = {p.name for p in folder.glob("*.md") if p.name != "README.md"}
    assert len(rows) == len(files) and {r[1] for r in rows} == files
    seen = set()
    for spec_id, filename, deps, status in rows:
        assert spec_id not in seen and filename.startswith(spec_id + "-")
        assert status.strip()
        if deps != "—":
            assert set(deps.split(", ")) <= seen
        seen.add(spec_id)
