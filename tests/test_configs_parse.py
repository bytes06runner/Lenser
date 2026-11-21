"""Every committed config is valid YAML (D-103: the A3 protocol file was tagged with a syntax error)."""

import pytest
import yaml

from conftest import REPO_ROOT

CONFIGS = sorted((REPO_ROOT / "configs").glob("*.yaml"))


@pytest.mark.parametrize("path", CONFIGS, ids=[p.name for p in CONFIGS])
def test_config_parses(path):
    assert isinstance(yaml.safe_load(path.read_text()), dict)
