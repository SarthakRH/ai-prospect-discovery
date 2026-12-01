import asyncio
from app.models import Cluster, SourceRecord
from app.schemas import Intent, Location, RelevanceBatch, RelevanceVerdict
import app.services.relevance_service as rs

def _intent(target):
    return Intent(is_valid_query=True, interest="Football", audience="Football lovers", target_type=target,
                  location=Location(city="Washington", state="DC", country="USA", country_code="US"),
                  location_aliases=["Washington DC"], location_exclusions=[], interest_keywords=["football"],
                  role_keywords=[], business_category=None)

def _cluster(text):
    r = SourceRecord(platform="LinkedIn", url="https://www.linkedin.com/in/x", name="X Y", handle="x",
                     text=text, found_via="serp", query="q")
    return Cluster(records=[r], name="X Y")

def _run(cluster, intent, verdict, monkeypatch):
    async def fake(system, user, schema, usage):
        return RelevanceBatch(verdicts=[verdict])
    monkeypatch.setattr(rs, "structured", fake)
    asyncio.run(rs.evaluate([cluster], intent, {}, []))
    return cluster.status

def test_individual_keyword_without_personal_interest_is_not_confirmed(monkeypatch):
    c = _cluster("Ticket sales manager, Washington Football Team. Washington DC")
    v = RelevanceVerdict(id=0, entity_type="person", interest_match=False, location_match=True, evidence_quote="")
    assert _run(c, _intent("individual"), v, monkeypatch) == "possible"

def test_individual_with_personal_interest_stays_confirmed(monkeypatch):
    c = _cluster("Lifelong football fan, plays Sunday league. Washington DC")
    v = RelevanceVerdict(id=0, entity_type="person", interest_match=True, location_match=True,
                         evidence_quote="Lifelong football fan")
    assert _run(c, _intent("individual"), v, monkeypatch) == "confirmed"

def test_business_seo_page_is_rejected(monkeypatch):
    c = _cluster("Best football agency in Washington DC")
    v = RelevanceVerdict(id=0, entity_type="other", interest_match=True, location_match=True, evidence_quote="")
    assert _run(c, _intent("business"), v, monkeypatch) == "rejected"

def test_listicle_page_is_rejected(monkeypatch):
    c = _cluster("Discover New York's Top Marketing Agencies in 2026. Washington DC football")
    c.name = "Discover New York's Top Marketing Agencies in"
    v = RelevanceVerdict(id=0, entity_type="business", interest_match=True, location_match=True, evidence_quote="")
    assert _run(c, _intent("business"), v, monkeypatch) == "rejected"

def test_individual_queries_require_enthusiast_term():
    from app.services.query_service import build_site_query
    q = build_site_query(_intent("individual"), "Instagram")
    assert '"fan"' in q and '"football"' in q
