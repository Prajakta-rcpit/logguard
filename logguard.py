"""Command-line interface for LogGuard."""
import argparse
import json
from pathlib import Path
from log_analyzer import analyze_file

def main():
    parser = argparse.ArgumentParser(description="Analyse application log files.")
    parser.add_argument("--file", required=True, help="Path to the log file")
    parser.add_argument("--output", help="Optional JSON report output path")
    args = parser.parse_args()

    try:
        result = analyze_file(args.file)
    except (FileNotFoundError, ValueError) as exc:
        parser.error(str(exc))

    print(f"File: {result['file']}")
    print(f"Total lines: {result['total_lines']}")
    print(f"Errors: {result['error_count']}")
    print(f"Warnings: {result['warning_count']}")
    print("Level counts:")
    for level, count in result["counts"].items():
        print(f"  {level}: {count}")

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"Report saved to: {output_path}")

if __name__ == "__main__":
    main()
