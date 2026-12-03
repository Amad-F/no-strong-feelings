import json
from pathlib import Path

from app import fixtures, taxonomy

FRONTEND_COPY = Path(__file__).resolve().parents[2] / "frontend" / "lib" / "taxonomy.json"


def test_frontend_taxonomy_is_in_sync():
    expected = {
        "roles": taxonomy.ROLES,
        "levels": taxonomy.LEVELS,
        "companyTypes": taxonomy.COMPANY_TYPES,
        "workModes": taxonomy.WORK_MODES,
        "hours": taxonomy.HOURS,
        "budgets": taxonomy.BUDGETS,
        "learningStyles": taxonomy.LEARNING_STYLES,
        "locations": taxonomy.LOCATIONS,
    }
    actual = json.loads(FRONTEND_COPY.read_text(encoding="utf-8"))
    assert actual == expected, "frontend/lib/taxonomy.json is stale: run `python -m app.taxonomy` in backend/"


def test_every_domain_has_resources_and_project_ideas():
    for domain in taxonomy.ROLES:
        assert domain in fixtures.DOMAIN_BANK, domain
        assert fixtures.RESOURCES.get(domain), domain
        assert fixtures.PROJECT_IDEAS.get(domain), domain


def test_budget_and_hours_parsing():
    assert taxonomy.budget_value("Free only ($0)") == 0
    assert taxonomy.budget_value("Up to $1,000") == 1000
    assert taxonomy.hours_value("20+ hrs/week") == 25
