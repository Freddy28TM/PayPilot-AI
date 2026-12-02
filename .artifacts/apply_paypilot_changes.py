"""Apply the PayPilot AI auth + release changes to a repo. No editor needed.

Usage (from anywhere):
    python apply_paypilot_changes.py <path-to-repo-root> [path-to-tarball]

The tarball defaults to paypilot-submission-changes.tar.gz next to this script.
Existing files are backed up to <repo>/.pre-auth-backup/ before being replaced.
"""

import shutil
import sys
import tarfile
from pathlib import Path

if len(sys.argv) < 2:
    sys.exit(__doc__)

repo = Path(sys.argv[1]).expanduser().resolve()
tarball = (
    Path(sys.argv[2]).expanduser()
    if len(sys.argv) > 2
    else Path(__file__).resolve().parent / "paypilot-submission-changes.tar.gz"
)

if not (repo / "backend").is_dir() or not (repo / "frontend").is_dir():
    sys.exit(f"{repo} does not look like the PayPilot repo root (no backend/ or frontend/).")
if not tarball.is_file():
    sys.exit(f"Tarball not found: {tarball}")

backup = repo / ".pre-auth-backup"
with tarfile.open(tarball, "r:gz") as archive:
    for member in archive.getmembers():
        target = (repo / member.name).resolve()
        if not member.isfile() or repo not in target.parents:
            sys.exit(f"Refusing unsafe archive entry: {member.name}")
        if target.exists():
            saved = backup / member.name
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, saved)
        target.parent.mkdir(parents=True, exist_ok=True)
        with archive.extractfile(member) as source, open(target, "wb") as out:
            shutil.copyfileobj(source, out)
        print("wrote", member.name)

print(f"\nDone. Originals backed up in {backup}")
print("Next: python -m pytest -q")
