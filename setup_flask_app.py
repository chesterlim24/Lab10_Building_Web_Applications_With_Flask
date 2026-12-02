import os
import subprocess
import venv
from pathlib import Path


def _read_requirements(requirements_path: Path) -> list[str]:
    content = requirements_path.read_bytes()
    encoding = "utf-16" if content.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return [
        line.strip()
        for line in content.decode(encoding).splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def setup_flask_app() -> None:
    project_dir = Path(__file__).resolve().parent
    requirements_path = project_dir / "requirements.txt"
    if not requirements_path.is_file():
        raise FileNotFoundError(f"Requirements file not found: {requirements_path}")

    requirements = _read_requirements(requirements_path)
    if not requirements:
        raise ValueError(f"No requirements found in {requirements_path}")

    environment_dir = project_dir / "venv"
    if os.name == "nt":
        environment_python = environment_dir / "Scripts" / "python.exe"
    else:
        environment_python = environment_dir / "bin" / "python"

    if not environment_python.is_file():
        venv.create(environment_dir, with_pip=True)
    if not environment_python.is_file():
        raise FileNotFoundError(f"Could not create virtual environment at {environment_dir}")

    for folder in ("templates", "static", "instance"):
        (project_dir / folder).mkdir(parents=True, exist_ok=True)

    subprocess.run(
        [str(environment_python), "-m", "pip", "install", *requirements],
        check=True,
        cwd=project_dir,
    )
    print(f"Installed {len(requirements)} packages and prepared the Flask project.")


if __name__ == "__main__":
    setup_flask_app()