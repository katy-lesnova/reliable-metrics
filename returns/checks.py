"""Clean the data before anybody sees a number, and say what was removed."""


def clean(events, owners):
    known = [e for e in events if e.lead in owners]
    unique = sorted(set(known), key=lambda e: e.at)
    return unique, {
        "events": len(events),
        "unknown leads": len(events) - len(known),
        "repeated records": len(known) - len(unique),
        "automatic messages not counted as answers": sum(e.who == "robot" for e in unique),
        "leads without an owner": sum(not owner for owner in owners.values()),
    }
