"""Rerun the analysis for all four projects (and regenerate practice data where a project uses it).

Run from the repository root:  py run_all.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECTS = ["01-sales-dashboard", "02-customer-churn", "03-netflix-trends", "04-job-market-salaries"]

for project in PROJECTS:
    for script in ("generate_data.py", "analyze.py"):
        path = ROOT / project / "scripts" / script
        if not path.exists():  # projects using real downloaded data have no generator
            continue
        print(f"== {project}: {script}")
        result = subprocess.run([sys.executable, str(path)], capture_output=True, text=True, cwd=ROOT / project)
        if result.returncode != 0:
            print(result.stderr)
            sys.exit(f"Failed in {project}/{script}")
print("All four projects ran successfully.")
