import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from send_outreach import build_work_queue, render_email, email_footer, FOLLOWUP_GAPS_DAYS
from markets import lang_of
import osm_leads

DAY = 86400
NOW = 2_000_000_000.0


def lead(email, city, category="Restaurant/Cafe"):
    return {"Business": "Chez Test", "Email": email, "Category": category, "Location": city}


def test_french_city_gets_french_first_email():
    subject, body = render_email(lead("a@x.fr", "Paris"), "initial")
    assert body.startswith("Bonjour")
    assert "Chez Test" in subject


def test_us_city_stays_english():
    _, body = render_email(lead("a@x.com", "Austin"), "initial")
    assert body.startswith("Hi")


def test_french_followups_are_french():
    for step in ("followup1", "followup2"):
        _, body = render_email(lead("a@x.be", "Bruxelles"), step)
        assert body.startswith("Bonjour"), step


def test_every_french_category_has_a_french_email():
    for cat in ("Restaurant/Cafe", "Bakery", "Barber", "Salon/Spa", "Pilates", "Clinic", "Other"):
        _, body = render_email(lead("a@x.fr", "Lyon", cat), "initial")
        assert body.startswith("Bonjour"), cat


def test_french_footer_has_french_opt_out():
    assert "non merci" in email_footer("fr")
    assert "no thanks" in email_footer("en")


def test_lang_of_french_and_belgian_cities():
    assert lang_of("Paris") == "fr"
    assert lang_of("Bruxelles") == "fr"
    assert lang_of("Austin") == "en"


def test_french_cities_are_in_the_lead_finder():
    for city in ("Paris", "Lyon", "Marseille", "Bruxelles"):
        assert city in osm_leads.CITIES


def test_new_leads_only_from_target_markets():
    leads = [lead("us@x.com", "Austin"), lead("fr@x.fr", "Paris")]
    q = build_work_queue(leads, {}, NOW, 50, markets={"fr"})
    assert [(l["Email"], a) for l, a in q] == [("fr@x.fr", "initial")]


def test_followups_still_go_to_old_us_leads():
    gap = FOLLOWUP_GAPS_DAYS[1]
    state = {"us@x.com": {"status": "sent", "sent_at": NOW - gap * DAY, "followup_status": "none"}}
    q = build_work_queue([lead("us@x.com", "Austin")], state, NOW, 50, markets={"fr"})
    assert [(l["Email"], a) for l, a in q] == [("us@x.com", "followup1")]


def test_refill_only_searches_target_market_cities(tmp_path, monkeypatch):
    asked = []
    monkeypatch.setattr(osm_leads, "fetch_city", lambda city, deadline=None: asked.append(city) or [])
    monkeypatch.setenv("NEW_LEAD_MARKETS", "fr")
    osm_leads.generate_leads(limit=5, pool_file=str(tmp_path / "pool.csv"), budget_seconds=30)
    assert asked and all(lang_of(c) == "fr" for c in asked)
