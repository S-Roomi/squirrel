import stat
from contextlib import closing

from squirrel.db import connect, default_db_path
from squirrel.device import get_device_id


def mode(path):
    return stat.S_IMODE(path.stat().st_mode)


def test_new_database_and_folder_are_owner_only(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    db = default_db_path()
    with closing(connect()) as conn:
        conn.execute(
            "INSERT INTO events (id, device_id, type, start_ms, command)"
            " VALUES ('a', 'd', 'shell', 1, 'ls')"
        )
        conn.commit()
        # The WAL and shared-memory files exist while the connection is open.
        wal = db.with_name(db.name + "-wal")
        shm = db.with_name(db.name + "-shm")
        assert wal.exists() and shm.exists()
        assert mode(wal) == 0o600
        assert mode(shm) == 0o600
    assert mode(db.parent) == 0o700
    assert mode(db) == 0o600


def test_existing_database_and_folder_are_tightened(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    db = default_db_path()
    db.parent.mkdir(mode=0o755)
    db.parent.chmod(0o755)
    connect().close()
    db.chmod(0o644)

    connect().close()

    assert mode(db.parent) == 0o700
    assert mode(db) == 0o600


def test_explicit_path_leaves_its_folder_alone(tmp_path):
    tmp_path.chmod(0o755)
    connect(tmp_path / "test.db").close()
    assert mode(tmp_path) == 0o755
    assert mode(tmp_path / "test.db") == 0o600


def test_device_id_is_owner_only(tmp_path):
    path = tmp_path / "squirrel" / "device_id"
    get_device_id(path)
    assert mode(path) == 0o600
    assert mode(path.parent) == 0o700
