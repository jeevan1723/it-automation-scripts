"""Inbox triage: pre-sort customer inquiries and prepare draft replies.

Every draft is a SUGGESTION. A person must read, edit and approve each one
before anything is sent. This script never sends emails.

Usage:
    python triage.py sample_inquiries.csv drafts.csv

It uses simple keyword rules (no AI model, no internet). The rules are kept
in one place (CATEGORIES) so colleagues can read and improve them.
"""
import csv
import sys

# category -> (keywords, reply template). Keywords are lowercase, German + English.
CATEGORIES = {
    "damage_report": (
        ["schaden", "beschädigt", "rohr", "unfall", "damage", "damaged", "accident"],
        "Thank you for your message. We are sorry to hear about the damage. "
        "To open your claim, please tell us: (1) your policy number, "
        "(2) when and where it happened, (3) if there are photos available.",
    ),
    "billing": (
        ["rechnung", "abgebucht", "erstatt", "invoice", "refund", "charged", "payment"],
        "Thank you for your message. We are checking the invoice you mention "
        "and will come back to you shortly. Could you send us the invoice "
        "number and the date of the payment, if not already included?",
    ),
    "order_status": (
        ["order", "tracking", "bestellung", "lieferung", "delivery", "arrive"],
        "Thank you for your message. We are checking the status of your order "
        "and will send you the current tracking information.",
    ),
    "contract": (
        ["vertrag", "kündigung", "kündigungsfrist", "contract", "cancel"],
        "Thank you for your message. We have noted your request about your "
        "contract. A colleague will confirm the details with you.",
    ),
    "address_change": (
        ["adresse", "umgezogen", "address", "moved"],
        "Thank you for letting us know. We will update your address and "
        "send you a confirmation.",
    ),
    "complaint": (
        ["beschwerde", "inakzeptabel", "complaint", "unacceptable"],
        "Thank you for your message, and we are sorry for the inconvenience. "
        "A colleague will contact you personally as soon as possible.",
    ),
    "technical_issue": (
        ["login", "system", "down", "error", "fehler", "not work", "funktioniert nicht"],
        "Thank you for your message. We are sorry for the trouble. "
        "A colleague from technical support is looking into it now "
        "and will contact you as soon as possible.",
    ),
    "thanks": (
        ["thank you", "danke", "thanks"],
        "Thank you for your kind words. We are happy we could help.",
    ),
}

URGENT_WORDS = ["urgent", "dringend", "asap", "sofort", "system down", "steht unter wasser"]
# Categories where a draft must always be checked closely by a person.
SENSITIVE = {"damage_report", "complaint", "billing", "contract", "technical_issue"}


def classify(text):
    """Return the category with the most keyword hits, or 'unknown'."""
    text = text.lower()
    best, best_hits = "unknown", 0
    for name, (keywords, _) in CATEGORIES.items():
        hits = sum(1 for k in keywords if k in text)
        if hits > best_hits:
            best, best_hits = name, hits
    return best


def is_urgent(text):
    text = text.lower()
    return any(w in text for w in URGENT_WORDS)


def triage(row):
    text = f"{row['subject']} {row['body']}"
    category = classify(text)
    urgent = is_urgent(text)
    if category == "unknown":
        draft = ""
        note = "No category found. A person should read this and reply."
    else:
        draft = CATEGORIES[category][1]
        note = ""
    # Anything unknown, urgent or sensitive gets flagged for close review.
    close_review = category == "unknown" or urgent or category in SENSITIVE
    return {
        "id": row["id"],
        "from": row["from"],
        "subject": row["subject"],
        "category": category,
        "urgent": "yes" if urgent else "no",
        "review_level": "close review" if close_review else "quick check",
        "draft_reply": draft,
        "note": note,
        "approved_by": "",  # a person fills this in before sending
    }


def main(src, dst):
    with open(src, newline="", encoding="utf-8") as f:
        rows = [triage(r) for r in csv.DictReader(f)]
    # urgent first, then by category
    rows.sort(key=lambda r: (r["urgent"] != "yes", r["category"]))
    with open(dst, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    urgent = sum(1 for r in rows if r["urgent"] == "yes")
    unknown = sum(1 for r in rows if r["category"] == "unknown")
    print(f"{len(rows)} inquiries sorted. {urgent} urgent, {unknown} need a person to read.")
    print(f"Drafts written to {dst}. Nothing has been sent.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python triage.py <inquiries.csv> <drafts.csv>")
    main(sys.argv[1], sys.argv[2])
