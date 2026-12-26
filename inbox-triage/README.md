# Inbox triage (sample project)

A small tool that pre-sorts customer inquiries and prepares draft replies.
A person always reads, edits and approves each draft. The script never sends emails.

## What it does

1. Reads inquiries from a CSV file (id, from, subject, body).
2. Puts each one into a category (billing, damage report, order status, contract, address change, complaint, technical issue, thanks) using keyword rules in German and English.
3. Marks urgent inquiries and puts them first.
4. Prepares a draft reply from a template for the category.
5. Marks how closely a person should check the draft: "close review" for sensitive, urgent or unknown inquiries, "quick check" for simple ones.
6. Leaves an `approved_by` column empty, so a person signs off each draft.

All inquiries in `sample_inquiries.csv` are fictitious.

## Run it

```
python triage.py sample_inquiries.csv drafts.csv
```

Needs Python 3 only. No packages, no internet.

## Result on the sample data

12 inquiries sorted, 2 urgent, 1 unknown (needs a person to read it).

## Known limits

- The rules are simple keywords, so unusual wording can be sorted wrongly. During testing, an urgent login problem was first sorted as "order status" because it contained the word "orders". I fixed it by adding a "technical issue" category. Reading the output and fixing such cases is part of the work.
- Drafts are templates and do not use the details of each message.
- Short or unclear messages (like inquiry 11) get no draft and go to a person.

## Ideas for the next step

- Test with real (anonymised) inquiries from colleagues and add the keywords they miss.
- Replace the keyword rules with an AI model that reads the whole message and writes a draft that uses its details, keeping the same rule: a person approves every reply.
- Add a follow-up question for incomplete damage reports.
