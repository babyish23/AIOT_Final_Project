"""把網站與分析引擎組成 GitHub Pages 能直接開的靜態目錄。"""

import json
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"


def main() -> None:
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()
    for name in ("index.html", "app.js", "styles.css"):
        shutil.copy(ROOT / "web" / name, SITE / name)
    (SITE / ".nojekyll").write_text("", encoding="utf-8")

    files: list[str] = []
    for path in (ROOT / "app").rglob("*.py"):
        if "__pycache__" in path.parts:
            continue
        rel = path.relative_to(ROOT).as_posix()
        dest = SITE / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, dest)
        files.append(rel)

    (SITE / "data").mkdir()
    for stem in ("routes", "weather", "knowledge"):
        raw = yaml.safe_load((ROOT / "data" / f"{stem}.yaml").read_text(encoding="utf-8"))
        rel = f"data/{stem}.json"
        (SITE / rel).write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
        files.append(rel)

    (SITE / "files.json").write_text(json.dumps(files, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {SITE} ({len(files)} engine files)")


if __name__ == "__main__":
    main()
