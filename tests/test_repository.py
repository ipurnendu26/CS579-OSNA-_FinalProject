from pathlib import Path

import main


ROOT = Path(__file__).resolve().parents[1]


def test_pipeline_scripts_exist():
    missing = [script for script in main.SCRIPTS if not (ROOT / script).is_file()]
    assert missing == []


def test_pipeline_has_numbered_stages():
    assert len(main.SCRIPTS) == 7
    assert all(Path(script).name[:2].isdigit() for script in main.SCRIPTS)
