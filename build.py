"""Connectors -> checks -> journeys -> numbers -> one page and one JSON file.

    python3 build.py            the example
    python3 build.py my_data    a folder saved by your own connectors
"""

import json
import sys
from datetime import datetime
from pathlib import Path

import connectors
from returns import checks, example_data, journey, numbers

ROOT = Path(__file__).parent


def analyse(folder, today):
    rules = json.loads((ROOT / "rules.json").read_text())
    owners, events = connectors.hubspot(folder / "hubspot.json")
    events += connectors.warehouse_calls(folder / "calls.csv") + connectors.messages(folder / "messages.json")
    events, quality = checks.clean(events, owners)
    moments = journey.find_moments(events, owners, rules, today)
    return {"as_of": today.date().isoformat(), "rules": rules, **numbers.report(moments, rules), "checks": quality}


def main():
    if len(sys.argv) > 1:
        result = analyse(Path(sys.argv[1]), datetime.now())
    else:
        example_data.save(ROOT / "example")
        result = analyse(ROOT / "example", example_data.TODAY)
    out = ROOT / "docs"
    out.mkdir(exist_ok=True)
    (out / ".nojekyll").touch()
    (out / "report.json").write_text(json.dumps(result, indent=1))
    page = (ROOT / "web" / "template.html").read_text()
    (out / "index.html").write_text(page.replace("__REPORT__", json.dumps(result).replace("</", "<\\/")))
    print(json.dumps({k: result[k] for k in ("returned", "new_leads", "checks")}, indent=1))


if __name__ == "__main__":
    main()
