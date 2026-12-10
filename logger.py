import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

log_file = "actions_log.json"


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
    except (OSError, ValueError, TypeError) as error:
        print(f"Action non enregistrée dans {path} : {error}")
