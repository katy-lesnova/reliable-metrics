# Reliable Metrics

A personal project. All data inside is only an example.

Leads go quiet, CRM keeps in touch with them, and some come back. This report shows whether sales answers when they do.

![Report](docs/preview.png)

## Two questions

1. **How fast and how well do we work with leads who come back after nurture?** By channel: they called, replied to an SMS, or replied to an email. Where is each one after 7 days: in active work, back in CRM as unresponsive, or never answered?
2. **How does each rep follow up?** Answered in time, and left without an answer.

The first call to a new lead is shown next to it for comparison.

## Clear rules first, numbers second

Reports stop matching when people mean different things by the same word. So the definitions come first, in [`skill/SKILL.md`](skill/SKILL.md). It is shared context for the team and for Claude: what a return is, what counts as an answer, what is left out.

Claude pulls the data through connectors, runs the report and explains it. It does not calculate: every number comes from tested code.

## How it works

```
HubSpot ───────┐
warehouse ─────┼─> connectors ─> checks ─> journey of each lead ─> numbers ─> page + JSON
SMS and email ─┘
```

- **Connectors** turn every source into the same kind of event.
- **Checks** remove repeated records and unknown leads, and report how many.
- **Journey** reads events in order: with sales, in nurture, returned, answered. A CRM stage shows where a lead is, not how it got there.

## Run it

Python 3.11 or newer, no packages.

```bash
python3 build.py                      # the example -> docs/index.html
python3 -m unittest discover -s tests
python3 build.py my_data              # three files saved by your own connectors
```

## Limits

- A return younger than 7 days is not counted yet, or the last week would always look bad.
- The report shows that fast answers and active leads go together. It does not prove that one causes the other.
