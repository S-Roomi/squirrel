import os
import uuid
from pathlib import Path

from squirrel.db import default_db_path


def default_device_id_path() -> Path:
    return default_db_path().parent / "device_id"


def get_device_id(path: str | Path | None = None) -> str:
    """Return this machine's device ID, creating it on first use."""
    path = Path(path) if path else default_device_id_path()
    if path.exists():
        return path.read_text().strip()

    path.parent.mkdir(parents=True, exist_ok=True)
    new_id = uuid.uuid4().hex
    # Write to a temp file, then link it into place. os.link fails if the file
    # already exists, so two processes racing here still end up with one ID.
    tmp = path.with_name(f"{path.name}.{new_id}.tmp")
    tmp.write_text(new_id + "\n")
    try:
        os.link(tmp, path)
    except FileExistsError:
        pass
    finally:
        tmp.unlink()
    return path.read_text().strip()
