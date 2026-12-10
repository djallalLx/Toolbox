"""Exports autonomes du journal, sans ressources distantes."""
import json
import os
import tempfile
from collections import Counter
from html import escape
from pathlib import Path

import logger


def html_report(rows):
    counts = Counter(str(row["module"]) for row in rows)
    totals = "".join(f"<li>{escape(name)} · {count}</li>" for name, count in counts.most_common())
    body = "".join("<tr>" + "".join(f"<td>{escape(str(row[k]))}</td>"
                    for k in ("timestamp", "module", "action")) + "</tr>" for row in rows)
    return f"""<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Toolbox · Journal</title><style>
body{{font:16px/1.5 system-ui;color:#183346;max-width:70rem;margin:4% auto;padding:1rem}}
small{{color:#08685e;font-weight:bold;letter-spacing:.14em}}
ul{{display:flex;flex-wrap:wrap;gap:1rem;list-style:none;padding:0}}
li{{background:#def4ef;padding:.4rem .8rem;border-radius:.4rem}}
table{{width:100%;border-collapse:collapse;table-layout:fixed}}
td,th{{padding:.7rem;text-align:left;vertical-align:top;overflow-wrap:anywhere;white-space:pre-wrap}}
th{{background:#183346;color:white}}td{{border-bottom:1px solid #ccd7dc}}
tr:nth-child(even){{background:#f4f8fa}}th:nth-child(2){{width:17%}}
</style><small>TOOLBOX / 2.0</small><h1>Journal d’audit</h1>
<p>{len(rows)} événements enregistrés. Une ouverture de module ne confirme aucun résultat.</p>
<ul>{totals}</ul><table><thead><tr><th>Date</th><th>Module</th><th>Activité</th></tr></thead>
<tbody>{body}</tbody></table></html>"""


def export(kind="pdf"):
    if kind == "pdf":
        from generate_report import generate_report
        return generate_report()
    if kind not in ("html", "json"):
        raise ValueError("Format inconnu")
    rows = logger.read_logs(logger.log_file)
    if not rows:
        print("Journal vide. Aucun export.")
        return None
    content = html_report(rows) if kind == "html" else json.dumps(rows, ensure_ascii=False, indent=2)
    path = Path(logger.log_file).with_name("rapport." + kind)
    temp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with temp:
            temp.write(content.encode("utf-8"))
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)
    print(f"Rapport enregistré dans {path}")
    return path
