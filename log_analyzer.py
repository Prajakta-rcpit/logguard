"""Core log parsing and summarization functions."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import re

LEVELS = ("INFO", "WARNING", "ERROR", "DEBUG", "CRITICAL")
LEVEL_PATTERN = re.compile(r"\b(INFO|WARNING|ERROR|DEBUG|CRITICAL)\b", re.IGNORECASE)
TIMESTAMP_PATTERN = re.compile(
    r"^(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})\s+"
)

def parse_line(line: str) -> dict:
    """Parse one log line. Unknown formats are retained as OTHER."""
    raw = line.rstrip("\n")
    timestamp = None
    match = TIMESTAMP_PATTERN.match(raw)
    if match:
        timestamp = match.group(1)

    remainder = raw[match.end():].strip() if match else raw.strip()
    level_match = LEVEL_PATTERN.search(remainder)
    level = level_match.group(1).upper() if level_match else "OTHER"

    # Most application logs put the level immediately after the timestamp.
    leading_level = LEVEL_PATTERN.match(remainder)
    if leading_level:
        message = remainder[leading_level.end():].strip(" :-")
    else:
        message = remainder

    return {
        "timestamp": timestamp,
        "level": level,
        "message": message or raw,
        "raw": raw,
    }

def analyze_file(file_path: str | Path) -> dict:
    """Read a log file and return counts, latest errors and repeated errors."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Log file not found: {path}")
    if not path.is_file():
        raise ValueError(f"Not a regular file: {path}")

    entries = []
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if line.strip():
                entries.append(parse_line(line))

    counts = Counter(entry["level"] for entry in entries)
    error_entries = [entry for entry in entries if entry["level"] in ("ERROR", "CRITICAL")]
    warning_entries = [entry for entry in entries if entry["level"] == "WARNING"]
    repeated = Counter(entry["message"] for entry in error_entries)

    return {
        "file": str(path),
        "total_lines": len(entries),
        "counts": {level: counts.get(level, 0) for level in (*LEVELS, "OTHER")},
        "error_count": len(error_entries),
        "warning_count": len(warning_entries),
        "top_errors": [
            {"message": message, "count": count}
            for message, count in repeated.most_common(10)
        ],
        "latest_errors": error_entries[-10:],
    }
