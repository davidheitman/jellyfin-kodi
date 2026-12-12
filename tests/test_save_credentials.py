# -*- coding: utf-8 -*-

import json
import os
import stat
import sys

import pytest

import jellyfin_kodi.database as database

pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="POSIX permissions")


def test_save_credentials_creates_an_owner_only_file(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "ADDON_DATA", str(tmp_path))
    database.save_credentials({"Servers": []})

    path = str(tmp_path / "data.json")

    with open(path, "rb") as infile:
        assert json.loads(infile.read()) == {"Servers": []}

    assert stat.S_IMODE(os.stat(path).st_mode) == 0o600


def test_save_credentials_restricts_an_existing_file(tmp_path, monkeypatch):
    path = tmp_path / "data.json"
    path.write_text("{}", encoding="utf-8")
    os.chmod(str(path), 0o644)

    monkeypatch.setattr(database, "ADDON_DATA", str(tmp_path))
    database.save_credentials({"Servers": []})

    assert stat.S_IMODE(os.stat(str(path)).st_mode) == 0o600
