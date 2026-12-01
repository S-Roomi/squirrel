import os
import sqlite3
from pathlib import Path

MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def default_db_path() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / "squirrel" / "squirrel.db"


def migrate(conn: sqlite3.Connection) -> None:
    current = conn.execute("PRAGMA user_version").fetchone()[0]

    for f in sorted(MIGRATIONS_DIR.glob("*.sql")):
        version = int(f.name.split("_")[0])
        if version <= current:
            continue

        conn.executescript(
            f"BEGIN;\n{f.read_text()}\nPRAGMA user_version = {version};\nCOMMIT;"
        )


def make_private_file(path: Path) -> None:
    """Create `path` if needed and make it readable by the owner only (0600)."""
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    os.close(fd)
    os.chmod(path, 0o600)  # also tightens a file that already existed


def connect(path: str | Path | None = None) -> sqlite3.Connection:
    use_default = path is None
    path = Path(path) if path else default_db_path()
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if use_default:
        # Only lock down our own data folder, never a folder the caller chose.
        os.chmod(path.parent, 0o700)
    # SQLite gives the -wal and -shm files the same permissions as the database,
    # so making the database private before connecting covers them too.
    make_private_file(path)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode = WAL")
    migrate(conn)
    return conn
