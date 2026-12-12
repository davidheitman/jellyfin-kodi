# -*- coding: utf-8 -*-

import json
import os
import stat
import sys

import pytest

import jellyfin_kodi.database as database


def test_write_json(tmp_path):
    path = str(tmp_path / "data.json")
    database._write_json(path, {"Servers": []})

    with open(path, "rb") as infile:
        assert json.loads(infile.read()) == {"Servers": []}

    assert os.listdir(str(tmp_path)) == ["data.json"]


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX permissions")
def test_write_json_is_owner_only(tmp_path):
    path = str(tmp_path / "data.json")
    database._write_json(path, {"Servers": []})

    assert stat.S_IMODE(os.stat(path).st_mode) == 0o600


def test_a_failed_write_keeps_the_old_file(tmp_path, monkeypatch):
    path = tmp_path / "data.json"
    path.write_text('{"Servers": ["old"]}', encoding="utf-8")

    def broken_fsync(fd):
        raise OSError("disk full")

    monkeypatch.setattr(database.os, "fsync", broken_fsync)

    with pytest.raises(OSError):
        database._write_json(str(path), {"Servers": []})

    assert path.read_text(encoding="utf-8") == '{"Servers": ["old"]}'
    assert os.listdir(str(tmp_path)) == ["data.json"]


def test_a_refused_rename_keeps_the_old_file(tmp_path, monkeypatch):
    path = tmp_path / "data.json"
    path.write_text('{"Servers": ["old"]}', encoding="utf-8")

    def locked(src, dst):
        raise PermissionError("in use by another process")

    monkeypatch.setattr(database.os, "replace", locked)
    database._write_json(str(path), {"Servers": []})

    assert path.read_text(encoding="utf-8") == '{"Servers": ["old"]}'
    assert os.listdir(str(tmp_path)) == ["data.json"]
