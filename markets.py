"""Which language each lead city speaks, and which markets get new first emails.

France and Belgium (French-speaking cities only) are the target since 2026-11-27.
B2B cold email to a work address is allowed there when it is about the
business and carries an easy opt-out, which the footer provides.
US and Philippine leads already in a sequence still get their follow-ups.
"""
import os

FRENCH_CITIES = {
    # France
    "Paris", "Lyon", "Marseille", "Lille", "Toulouse", "Nice", "Bordeaux",
    "Nantes", "Montpellier", "Strasbourg",
    # Belgium (French-speaking)
    "Bruxelles", "Liège", "Charleroi",
}


def lang_of(city):
    """'fr' for a French or Belgian city, 'en' for everything else."""
    return "fr" if (city or "").strip() in FRENCH_CITIES else "en"


def new_lead_markets():
    """Languages whose never-emailed leads may get a first email.

    NEW_LEAD_MARKETS="fr" (default) or "fr,en". Empty string = every market.
    """
    raw = os.environ.get("NEW_LEAD_MARKETS", "fr")
    langs = {x.strip().lower() for x in raw.split(",") if x.strip()}
    return langs or None
