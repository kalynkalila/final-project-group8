"""
Team member records for LINOVA.

Edit the entries below to update names, student IDs, majors, batches,
or profile photo filenames (place photos inside `assets/team/`).
"""

from pathlib import Path
from typing import Dict, List, Optional

TEAM_ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets" / "team"

TEAM_MEMBERS: List[Dict[str, Optional[str]]] = [
    {
        "name": "Azka Rizuma",
        "student_id": "004202500029",
        "major": "Industrial Engineering",
        "batch": "2025",
        "initials": "AR",
        "photo_filename": "azka_rizuma.jpg",
    },
    {
        "name": "Kalyn Kalila",
        "student_id": "004202500012",
        "major": "Industrial Engineering",
        "batch": "2025",
        "initials": "KK",
        "photo_filename": "kalyn_kalila.jpg",
    },
    {
        "name": "Salsabila Nur Rahmadhany",
        "student_id": "004202500146",
        "major": "Industrial Engineering",
        "batch": "2025",
        "initials": "SN",
        "photo_filename": "salsabila_nur_rahmadhany.jpg",
    },
]


def resolve_member_photo(member: Dict[str, Optional[str]]) -> Optional[Path]:
    """Return the path to a member's real photo if it exists in assets/team/."""
    filename = member.get("photo_filename")
    if not filename:
        return None

    candidate = TEAM_ASSETS_DIR / filename
    if candidate.is_file():
        return candidate

    # Also check common alternate extensions with the same stem.
    stem = Path(filename).stem
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        alt = TEAM_ASSETS_DIR / f"{stem}{ext}"
        if alt.is_file():
            return alt

    return None
