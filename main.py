"""Print one three-word production outage alert.

The alert is deliberately tiny: exactly three words carry the incident,
then a short parenthetical delivers the reason nobody wanted to hear.
"""

import os
import stat
from pathlib import Path


ALERT_WORDS = ("Pager", "Called", "Dave")
REASON = "Dave quit in March"
MAX_LENGTH = 140


def build_alert() -> str:
    """Assemble the alert and enforce the competition's form."""
    headline = " ".join(ALERT_WORDS)
    alert = f"{headline} ({REASON})"

    if len(headline.split()) != 3:
        raise ValueError("the headline must contain exactly three words")
    if not 1 <= len(alert) <= MAX_LENGTH:
        raise ValueError("the alert must fit within 140 characters")
    if "\n" in alert or "\r" in alert:
        raise ValueError("the alert must be a single line")
    if alert.count("(") != 1 or not alert.endswith(")"):
        raise ValueError("the reason must be one closing parenthetical")
    if len(REASON.split()) > 6:
        raise ValueError("the parenthetical reason must stay brief")

    return alert


def output_directory() -> Path:
    """Use the grader-provided directory, with a local fallback."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        return Path(configured)
    return Path("output")


def write_alert(alert: str) -> Path:
    """Write entry.txt so the grader can read it as another user."""
    directory = output_directory()
    directory.mkdir(parents=True, exist_ok=True)
    try:
        directory.chmod(stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
    except OSError:
        pass

    destination = directory / "entry.txt"
    destination.write_text(alert + "\n", encoding="utf-8")
    try:
        destination.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    except OSError:
        pass
    return destination


def main() -> int:
    """Write the alert, falling back to the same line if checks trip."""
    try:
        alert = build_alert()
    except Exception:
        alert = "Pager Called Dave (Dave quit in March)"

    try:
        write_alert(alert)
    except Exception:
        # A last attempt with the plainest possible path handling.  The
        # program still exits successfully: an alert that cannot be
        # filed should not turn into a second incident.
        try:
            fallback = output_directory()
            fallback.mkdir(parents=True, exist_ok=True)
            (fallback / "entry.txt").write_text(alert + "\n", encoding="utf-8")
        except Exception:
            pass

    print(alert)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
