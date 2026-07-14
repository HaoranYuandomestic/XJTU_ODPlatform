import logging

import pytest

from od_platform.cli import reset_project as reset_module
from od_platform.common.paths import (
    APP_DIR,
    META_DIR,
    META_LOGGING_DIR,
    PROCESSED_DATA_DIR,
    ROOT_DIR,
    WORKSPACE_MARKER,
    _find_workspace_root,
    get_dirs_to_initialize,
    get_dirs_to_reset,
    get_files_to_preserve_during_reset,
    is_protected,
)
from od_platform.common.performance_utils import time_it
from od_platform.common.string_utils import format_table_row, get_display_width


@pytest.mark.unit
def test_marker_root_and_directory_contract():
    assert (ROOT_DIR / WORKSPACE_MARKER).is_file()
    assert APP_DIR == ROOT_DIR / "apps" / "platform"
    assert _find_workspace_root(APP_DIR / "src" / "nested" / "module.py") == ROOT_DIR
    assert len(get_dirs_to_initialize()) == 13


@pytest.mark.unit
def test_cjk_width_and_table_alignment():
    assert get_display_width("hello") == 5
    assert get_display_width("你好") == 4
    row = format_table_row(["2", "反光衣", "116"], [12, 20, 6], ["left", "left", "right"])
    assert get_display_width(row) == 40


@pytest.mark.unit
def test_time_it_preserves_metadata_and_logs(caplog):
    test_logger = logging.getLogger("od_platform.tests.performance")

    @time_it(name=lambda value: f"value:{value}", logger_instance=test_logger)
    def identity(value: int) -> int:
        """Identity function."""
        return value

    with caplog.at_level(logging.INFO, logger="od_platform.tests.performance"):
        assert identity(7) == 7
    assert identity.__name__ == "identity"
    assert identity.__doc__ == "Identity function."
    assert "value:7" in caplog.text


@pytest.mark.unit
def test_reset_targets_and_protection_layers():
    assert get_dirs_to_reset() == [
        PROCESSED_DATA_DIR,
        ROOT_DIR / "runs",
        ROOT_DIR / "models" / "trained",
        APP_DIR / "logging",
    ]
    assert META_DIR not in get_dirs_to_reset()
    assert META_LOGGING_DIR not in get_dirs_to_reset()
    assert ROOT_DIR / "runs" / "README.md" in get_files_to_preserve_during_reset(ROOT_DIR / "runs")
    assert is_protected(ROOT_DIR)
    assert is_protected(ROOT_DIR / "docs")
    assert is_protected(META_LOGGING_DIR)
    assert not is_protected(PROCESSED_DATA_DIR)


@pytest.mark.unit
def test_reset_is_dry_run_by_default_and_force_deletes_only_target(tmp_path, monkeypatch):
    target = tmp_path / "data" / "processed"
    target.mkdir(parents=True)
    (target / "derived.txt").write_text("derived", encoding="utf-8")
    (target / "README.md").write_text("tracked documentation", encoding="utf-8")
    raw_data = tmp_path / "data" / "raw"
    raw_data.mkdir(parents=True)
    (raw_data / "precious.txt").write_text("keep", encoding="utf-8")

    monkeypatch.setattr(reset_module, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(reset_module, "RAW_DATA_DIR", raw_data)
    monkeypatch.setattr(reset_module, "PRETRAINED_MODELS_DIR", tmp_path / "models" / "pretrained")
    monkeypatch.setattr(reset_module, "get_dirs_to_reset", lambda: [target])

    assert reset_module.reset_project() == 0
    assert target.exists()
    assert reset_module.reset_project(yes=True, force=True) == 0
    assert target.exists()
    assert not (target / "derived.txt").exists()
    assert (target / "README.md").read_text(encoding="utf-8") == "tracked documentation"
    assert (raw_data / "precious.txt").read_text(encoding="utf-8") == "keep"
