"""Follow each lead through time and find the moments that need an answer.

The journey is a small state machine: with sales -> in nurture -> returned ->
answered, or not. It reads events in order and never looks at the current
stage alone, because the stage shows where a lead is, not how it got there.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

NURTURE, UNRESPONSIVE = "nurture", "unresponsive"


@dataclass
class Moment:
    lead: str
    owner: str
    channel: str  # how the lead came back, or "new" for a first call to a new lead
    at: datetime
    answered_after: timedelta | None = None
    outcome: str = "no_answer"  # no_answer, active, back_to_crm


def is_contact(event, who, rules):
    if event.who != who or event.kind not in ("call", "sms", "email"):
        return False
    return event.kind != "call" or event.seconds >= rules["real_call_seconds"]


def find_moments(events, owners, rules, today):
    journeys = defaultdict(list)
    for e in events:
        journeys[e.lead].append(e)
    moments = []
    for lead, steps in journeys.items():
        in_nurture = False
        for n, e in enumerate(steps):
            if e.kind == "stage":
                in_nurture = e.detail in (NURTURE, UNRESPONSIVE)
            elif e.kind == "created" or in_nurture and is_contact(e, "lead", rules):
                moment = Moment(lead, owners[lead], "new" if e.kind == "created" else e.kind, e.at)
                in_nurture = False
                if follow(moment, steps[n + 1:], rules, today):
                    moments.append(moment)
    return moments


def follow(moment, later, rules, today):
    """Fill in what happened next. False if it is too early to say."""
    deadline = moment.at + timedelta(days=rules["look_again_after_days"])
    if deadline > today:
        return False
    for e in later:
        if e.at > deadline:
            break
        if moment.answered_after is None and any(is_contact(e, who, rules) for who in rules["human_senders"]):
            moment.answered_after = e.at - moment.at
            moment.outcome = "active"
        elif e.kind == "stage" and e.detail == UNRESPONSIVE and moment.answered_after is not None:
            moment.outcome = "back_to_crm"
    return True
