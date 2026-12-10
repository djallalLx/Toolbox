import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

from filelock import FileLock

data_dir = Path(os.environ.get("TOOLBOX_DATA_DIR") or Path.home() / ".toolbox")
log_file = data_dir / "actions_log.json"


def read_logs(path):
    try:
        with Path(path).open(encoding="utf-8-sig") as source:
            logs = json.load(source)
    except FileNotFoundError:
        return []
    if not isinstance(logs, list) or not all(
        isinstance(row, dict) and {"module", "action", "timestamp"} <= row.keys()
        for row in logs
    ):
        raise ValueError("Format du journal invalide")
    return logs


def log_action(module, action):
    path = Path(log_file)
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with FileLock(str(path) + ".lock", timeout=5):
            _append(path, module, action)
    except (OSError, ValueError, TypeError) as error:
        print(f"Action non enregistrée dans {path} : {error}")


def _append(path, module, action):
    logs = read_logs(path)
    logs.append(dict(module=module, action=action,
                     timestamp=datetime.now().astimezone().isoformat()))
    temp = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    )
    try:
        with temp:
            json.dump(logs, temp, ensure_ascii=False, indent=2)
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)
