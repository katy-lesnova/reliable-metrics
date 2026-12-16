"""Invents leads and saves them the way three real connectors would.

The story is written first (who came back, how, and what the rep did), then
spread over the sources with the mess real exports have: repeated records,
automatic messages, short dials and a lead nobody knows.
"""

import csv
import json
import random
from datetime import datetime, timedelta

TODAY = datetime(2026, 3, 16)
CHANNELS = {"call": (40, 20, 4), "sms": (43, 29, 16), "email": (21, 17, 10)}  # active, back to CRM, no answer
REPS = {"Rep A": (52, 2, 2), "Rep B": (45, 4, 5), "Rep C": (38, 4, 8), "Rep D": (21, 4, 15)}  # in time, late, never


def stories(rng):
    answers = [(rep, "in time") for rep, n in REPS.items() for _ in range(n[0])]
    answers += [(rep, "late") for rep, n in REPS.items() for _ in range(n[1])]
    silent = [rep for rep, n in REPS.items() for _ in range(n[2])]
    rng.shuffle(answers)
    rng.shuffle(silent)
    quick = iter([rng.uniform(0.2, 2.8) for _ in range(84)] + [3.0] * 4 + [rng.uniform(3.2, 21) for _ in range(68)])
    for channel, (active, back, none) in CHANNELS.items():
        for n in range(active + back):
            rep, speed = answers.pop()
            yield channel, rep, next(quick) if speed == "in time" else rng.uniform(30, 90), n >= active
        for _ in range(none):
            yield channel, silent.pop(), None, False


def save(folder):
    rng = random.Random(5)
    deals, stages, calls, texts = [], [], [], []
    iso = lambda t: t.isoformat(timespec="seconds") + "Z"

    def call(lead, at, direction, seconds, agent="person"):
        calls.append({"lead_id": lead, "started_at": iso(at), "direction": direction,
                      "agent_type": agent, "talk_seconds": seconds})

    def text(lead, at, channel, incoming, automatic=False):
        texts.append({"lead": lead, "time": iso(at), "channel": channel, "incoming": incoming, "automatic": automatic})

    for number, (channel, rep, hours, back) in enumerate(stories(rng), 1):
        lead = f"L{number:03}"
        returned = TODAY - timedelta(days=rng.uniform(8, 35))
        passed = returned - timedelta(days=rng.uniform(10, 40))
        gave_up = number % 4 == 0  # passed on within the first week, as unresponsive
        created = passed - (timedelta(days=6) if gave_up else timedelta(days=rng.uniform(9, 20)))
        deals.append({"id": lead, "owner": rep, "created": iso(created)})
        if number % 5 < 4:  # the first call to a new lead
            call(lead, created + timedelta(hours=rng.uniform(0.1, 20)), "outbound", rng.randrange(70, 900))
        stages.append({"deal": lead, "at": iso(passed), "to": "unresponsive" if gave_up else "nurture"})
        text(lead, returned - timedelta(hours=5), rng.choice(["sms", "email"]), False, automatic=True)
        if channel == "call":
            call(lead, returned, "inbound", rng.randrange(61, 400))
        else:
            text(lead, returned, channel, True)
        text(lead, returned + timedelta(minutes=1), "sms", False, automatic=True)
        if hours is None:
            if number % 2:
                call(lead, returned + timedelta(hours=2), "outbound", rng.randrange(3, 40))
            continue
        call(lead, returned + timedelta(hours=hours), "outbound", rng.randrange(70, 900))
        if back:
            stages.append({"deal": lead, "at": iso(returned + timedelta(days=6)), "to": "unresponsive"})

    texts += rng.sample(texts, 11)  # exports often overlap
    text("L999", TODAY - timedelta(days=9), "sms", True)
    folder.mkdir(exist_ok=True)
    (folder / "hubspot.json").write_text(json.dumps({"deals": deals, "stage_changes": stages}, indent=1))
    (folder / "messages.json").write_text(json.dumps(texts, indent=1))
    with (folder / "calls.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, calls[0])
        writer.writeheader()
        writer.writerows(calls)
