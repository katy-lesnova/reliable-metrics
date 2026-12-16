"""Each source speaks its own language. Here they all become one list of events.

    Event(lead, at, kind, who, detail)

Every function takes what the connector saved and knows nothing about the report.
"""

import csv
import json
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Event:
    lead: str
    at: datetime
    kind: str    # created, stage, call, sms, email
    who: str     # lead, rep, robot, system
    detail: str = ""
    seconds: int = 0


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).replace(tzinfo=None)


def hubspot(path):
    """Deals with their owner, and every stage change."""
    data = json.loads(path.read_text())
    owners = {d["id"]: d["owner"] for d in data["deals"]}
    events = [Event(d["id"], when(d["created"]), "created", "system") for d in data["deals"]]
    events += [Event(c["deal"], when(c["at"]), "stage", "system", c["to"]) for c in data["stage_changes"]]
    return owners, events


def warehouse_calls(path):
    """Result of sql/calls.sql."""
    with path.open(newline="") as f:
        return [Event(r["lead_id"], when(r["started_at"]), "call",
                      "lead" if r["direction"] == "inbound" else "robot" if r["agent_type"] == "bot" else "rep",
                      seconds=int(r["talk_seconds"])) for r in csv.DictReader(f)]


def messages(path):
    """SMS and email come from the same kind of export."""
    return [Event(m["lead"], when(m["time"]), m["channel"],
                  "lead" if m["incoming"] else "robot" if m["automatic"] else "rep")
            for m in json.loads(path.read_text())]
