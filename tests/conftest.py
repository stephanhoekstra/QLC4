import os, sys, shutil, subprocess, pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))


@pytest.fixture(scope="session")
def built(tmp_path_factory):
    """Copy the committed workspace and run every build script on the copy."""
    d = tmp_path_factory.mktemp("ws")
    ws = d / "Hidden-Workspace.qxw"
    shutil.copy(os.path.join(ROOT, "Hidden-Workspace.qxw"), ws)
    for script in sorted(os.listdir(os.path.join(ROOT, "build"))):
        if script.endswith(".py") and script[0].isdigit():
            subprocess.run([sys.executable, os.path.join(ROOT, "build", script), str(ws)], check=True)
    return str(ws)
