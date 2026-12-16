---
name: returned-leads
description: Answers questions about leads who came back after CRM nurture, how fast sales answered, and how each rep follows up. Use it for any question about returned leads.
---

# Returned leads

Shared context for the whole team, so everybody who asks gets the same numbers.

## What the words mean

- **Nurture**: sales passed the lead to CRM, which keeps in touch by email and SMS.
- **Return**: the first time a lead calls or writes after being passed to nurture. One return per stay in nurture, however many messages follow.
- **Answer**: the first real contact by a person after the return. Automatic messages and calls under one minute are not answers.
- **After 7 days** a return is in one of three places: in active work, back in CRM as unresponsive, or never answered by sales.
- A return younger than 7 days is not counted yet. Otherwise the last week always looks bad.

The limits live in `rules.json`. Do not change them to answer a question. Ask the team first.

## How to answer

1. Pull fresh data through the connectors: deals and stage changes from HubSpot, calls from the warehouse, SMS and email from the messaging tools. Save each as described in `connectors/`.
2. Run `python3 build.py`. It checks the data first.
3. Read the numbers from `docs/report.json`. Never count in your head and never estimate.
4. If the checks report unknown owners or leads, say so before giving any number.
5. Say what the numbers cannot show. A slow answer and a lost lead may share a cause: this is a correlation, not proof.

Do not put customer names into a shared report.
