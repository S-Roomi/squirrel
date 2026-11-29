from squirrel.db import connect
from squirrel.device import default_device_id_path, get_device_id
from squirrel.ingest import ingest_spool


def test_creates_id_on_first_use(tmp_path):
    path = tmp_path / "squirrel" / "device_id"  # parent dir does not exist yet
    device_id = get_device_id(path)
    assert len(device_id) == 32
    assert path.read_text().strip() == device_id


def test_same_id_every_time(tmp_path):
    path = tmp_path / "device_id"
    assert get_device_id(path) == get_device_id(path)


def test_reads_existing_id(tmp_path):
    path = tmp_path / "device_id"
    path.write_text("abc123\n")
    assert get_device_id(path) == "abc123"


def test_leaves_no_temp_files(tmp_path):
    get_device_id(tmp_path / "device_id")
    assert [p.name for p in tmp_path.iterdir()] == ["device_id"]


def test_default_path_lives_next_to_database(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert default_device_id_path() == tmp_path / "squirrel" / "device_id"


def test_ingest_stores_device_id(tmp_path):
    spool = tmp_path / "spool"
    spool.write_text("1792805765980\t1000\t0\t/tmp\tls\n")
    conn = connect(tmp_path / "test.db")
    ingest_spool(spool, conn, "my-device")
    assert conn.execute("SELECT device_id FROM events").fetchall() == [("my-device",)]
    conn.close()
