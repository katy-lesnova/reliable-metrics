"""Moments in, numbers out. Nothing here knows where the data came from."""

from collections import Counter, defaultdict
from datetime import timedelta
from statistics import median

OUTCOMES = ("active", "back_to_crm", "no_answer")


def summary(moments, rules):
    limit = timedelta(hours=rules["answer_within_hours"])
    answered = [m.answered_after for m in moments if m.answered_after is not None]
    outcomes = Counter(m.outcome for m in moments)
    return {
        "total": len(moments),
        "in_time": sum(a <= limit for a in answered),
        "median_hours": round(median(answered).total_seconds() / 3600, 1) if answered else None,
        **{name: outcomes[name] for name in OUTCOMES},
    }


def split(moments, key, rules):
    groups = defaultdict(list)
    for m in moments:
        groups[getattr(m, key)].append(m)
    return {name: summary(items, rules) for name, items in groups.items()}


def report(moments, rules):
    returned = [m for m in moments if m.channel != "new"]
    by_rep = split(returned, "owner", rules)
    return {
        "returned": summary(returned, rules),
        "by_channel": split(returned, "channel", rules),
        "by_rep": dict(sorted(by_rep.items(), key=lambda r: -r[1]["in_time"] / r[1]["total"])),
        "new_leads": summary([m for m in moments if m.channel == "new"], rules),
    }
