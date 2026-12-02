from pathlib import Path
import pytest
from log_analyzer import parse_line, analyze_file

def test_parse_error_line():
    entry = parse_line("2026-12-02 10:02:00 ERROR Database connection failed")
    assert entry["level"] == "ERROR"
    assert entry["timestamp"] == "2026-12-02 10:02:00"
    assert entry["message"] == "Database connection failed"

def test_analyze_counts(tmp_path):
    log = tmp_path / "test.log"
    log.write_text(
        "INFO started\nERROR failed\nWARNING slow\nERROR failed\n",
        encoding="utf-8",
    )
    result = analyze_file(log)
    assert result["total_lines"] == 4
    assert result["error_count"] == 2
    assert result["warning_count"] == 1
    assert result["top_errors"][0] == {"message": "failed", "count": 2}

def test_missing_file():
    with pytest.raises(FileNotFoundError):
        analyze_file("this-file-does-not-exist.log")

def test_blank_lines_are_ignored(tmp_path):
    log = tmp_path / "blank.log"
    log.write_text("\nINFO started\n\n", encoding="utf-8")
    assert analyze_file(log)["total_lines"] == 1
