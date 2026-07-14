import logging

import pytest

from od_platform.common.paths import (
    APP_DIR,
    ROOT_DIR,
    WORKSPACE_MARKER,
    _find_workspace_root,
    get_dirs_to_initialize,
)
from od_platform.common.performance_utils import time_it
from od_platform.common.string_utils import format_table_row, get_display_width


@pytest.mark.unit
def test_marker_root_and_directory_contract():
    assert (ROOT_DIR / WORKSPACE_MARKER).is_file()
    assert APP_DIR == ROOT_DIR / "apps" / "platform"
    assert _find_workspace_root(APP_DIR / "src" / "nested" / "module.py") == ROOT_DIR
    assert len(get_dirs_to_initialize()) == 12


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
