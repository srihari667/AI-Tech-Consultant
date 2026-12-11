
"""
Daily Knowledge Refresh
Runs the crawler, chunker and vector database builder in order.
"""

import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime


# ==========================================
# 1. FILE LOCATIONS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

LOG_FILE = BASE_DIR / "daily_refresh.log"


# ==========================================
# 2. PROGRAMS TO RUN
# ==========================================

SCRIPTS = [
    (
        "Article crawler",
        BASE_DIR / "ingestion" / "article_crawler.py"
    ),
    (
        "Text chunker",
        BASE_DIR / "ingestion" / "chunker.py"
    ),
    (
        "Vector database builder",
        BASE_DIR / "retrieval" / "vector_store.py"
    ),
]


# ==========================================
# 3. WRITE LOG MESSAGES
# ==========================================

def write_log(message):

    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    line = f"[{timestamp}] {message}"

    print(line, flush=True)

    with open(
        LOG_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(line + "\n")


# ==========================================
# 4. RUN ONE PROGRAM
# ==========================================

def run_script(name, script_path):

    if not script_path.exists():

        write_log(
            f"ERROR: File not found: {script_path}"
        )

        return False

    write_log(f"Starting: {name}")

    # Ensure child Python programs use UTF-8.
    child_env = os.environ.copy()
    child_env["PYTHONIOENCODING"] = "utf-8"

    try:

        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=child_env,
            timeout=6 * 60 * 60
        )

        if result.stdout:

            write_log(result.stdout)

        if result.stderr:

            write_log(result.stderr)

        if result.returncode != 0:

            write_log(f"FAILED: {name}")

            return False

        write_log(f"COMPLETED: {name}")

        return True

    except subprocess.TimeoutExpired:

        write_log(
            f"ERROR: {name} exceeded the 6-hour limit."
        )

        return False

    except Exception as error:

        write_log(f"ERROR: {error}")

        return False


# ==========================================
# 5. RUN COMPLETE REFRESH
# ==========================================

def run_refresh():

    write_log("=" * 55)

    write_log("DAILY KNOWLEDGE REFRESH STARTED")

    for name, script_path in SCRIPTS:

        success = run_script(
            name,
            script_path
        )

        if not success:

            write_log(
                "DAILY KNOWLEDGE REFRESH STOPPED."
            )

            return False

    write_log(
        "DAILY KNOWLEDGE REFRESH COMPLETED SUCCESSFULLY"
    )

    return True


# ==========================================
# 6. PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":

    run_refresh()
