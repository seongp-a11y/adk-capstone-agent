"""Validate Terraform IaC files and Agent CLI presence."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    ROOT / "main.tf",
    ROOT / "main.tf.json",
    ROOT / "infra" / "main.tf",
    ROOT / "infra" / "variables.tf",
    ROOT / "infra" / "outputs.tf",
    ROOT / "Dockerfile",
    ROOT / "app" / "cli.py",
]

def validate() -> None:
    missing = [str(p.relative_to(ROOT)) for p in REQUIRED_FILES if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing required IaC/CLI files: {missing}")
    print("All required IaC and CLI files verified.")

if __name__ == "__main__":
    validate()
