"""Zet de verwachte uitzendtijd van elk nummer in de meegeleverde database.

Gebruik: python tools/uitzendtijden.py

NPO geeft bij de lijst per nummer door wanneer het ongeveer te horen is.
"""
import json
import pathlib
import re
import sqlite3
import urllib.request

ROOT = pathlib.Path(__file__).parent.parent / "custom_components/npo_top2000"
CONST = (ROOT / "const.py").read_text()
EDITION = re.search(r"CURRENT_EDITION = (\d+)", CONST)[1]
URL = f"https://www.nporadio2.nl/api/charts/npo-radio-2-top-2000-van-{EDITION}-12-25"


def simplify(title: str) -> str:
    """Laat toevoegingen als "(Albumversie)" en leestekens weg."""
    return re.sub(r"\W", "", re.sub(r"\(.*?\)", "", title)).lower()


def main() -> None:
    """Read the list of NPO, check it and store the times."""
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        chart = json.load(response)["positions"]
    times = {song["position"]["current"]: song["broadcastUnixTime"] // 1000 for song in chart}

    assert set(times) == set(range(1, 2001)), "de lijst van NPO is niet compleet"
    assert all(times[p] > times[p + 1] for p in range(1, 2000)), "de tijden lopen niet op"

    db = sqlite3.connect(ROOT / "data/top2000.db")
    titles = dict(db.execute("SELECT position, title FROM songs WHERE position <= 2000"))
    wrong = [
        position
        for position, title in ((s["position"]["current"], s["track"]["title"]) for s in chart)
        if simplify(title) != simplify(titles[position])
    ]
    assert len(wrong) < 20, f"andere lijst dan in de database: {wrong}"

    with db:
        if "expected_at" not in {row[1] for row in db.execute("PRAGMA table_info(songs)")}:
            db.execute("ALTER TABLE songs ADD COLUMN expected_at INTEGER")
        db.executemany("UPDATE songs SET expected_at = ? WHERE position = ?", [(t, p) for p, t in times.items()])
    db.execute("VACUUM")
    print(len(times), "uitzendtijden, andere titels:", wrong)


if __name__ == "__main__":
    main()
