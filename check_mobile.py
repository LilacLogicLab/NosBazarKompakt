"""Check the scripts shipped to each platform using only Python 3."""
from pathlib import Path

root = Path(__file__).resolve().parent
android = root / "android" / "assets"
ios = root / "ios"

for name in ("filters.js", "mobile.js", "journal.html", "start.js", "speaker.js", "movers.js"):
    folders = [android, ios]
    if name in ("start.js", "speaker.js", "movers.js"):
        folders.insert(0, root)
    content = [(folder / name).read_text(encoding="utf-8-sig") for folder in folders]
    if len(set(content)) != 1:
        raise SystemExit(f"Platform copies differ for {name}")
    if name not in (ios / "NosBazarKompakt.xcodeproj/project.pbxproj").read_text():
        raise SystemExit(f"Missing iPhone resource {name}")
print("Shared resources match.")
