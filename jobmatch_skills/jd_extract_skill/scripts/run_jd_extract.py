"""Run JD Extract Skill from the command line."""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from jobmatch_skills.jd_extract_skill.skill import run


def main() -> None:
    parser = argparse.ArgumentParser(description="Run JD extraction skill.")
    parser.add_argument("--text", default="", help="Raw JD text.")
    parser.add_argument(
        "--file",
        default=str(PROJECT_ROOT / "jobmatch_skills" / "jd_extract_skill" / "assets" / "sample_jd.txt"),
        help="Path to a JD text file.",
    )
    args = parser.parse_args()

    if args.text.strip():
        jd_text = args.text
    else:
        jd_text = Path(args.file).read_text(encoding="utf-8")

    result = run(jd_text)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()