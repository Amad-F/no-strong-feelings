"""Single source of truth for every option the user can pick.

The frontend copy lives in frontend/lib/taxonomy.json. Regenerate it after editing this file:
    cd backend && python -m app.taxonomy
"""
import json
import pathlib

# category -> roles
ROLES: dict[str, list[str]] = {
    "AI & Data": [
        "AI/ML Engineer", "GenAI / LLM Engineer", "AI Agent Engineer", "Data Scientist", "Data Engineer", "Data Analyst",
        "Analytics Engineer", "Business Intelligence (BI) Developer", "MLOps Engineer", "Computer Vision Engineer",
        "NLP Engineer", "AI Research Scientist",
    ],
    "Software Engineering": [
        "Frontend Engineer", "Backend Engineer", "Full-Stack Engineer", "iOS Developer", "Android Developer",
        "Cross-Platform Mobile Developer", "Systems / Embedded Engineer", "Firmware Engineer", "Game Developer",
        "API / Integration Engineer", "Desktop Application Developer",
    ],
    "Security": [
        "SOC Analyst", "Penetration Tester", "Cloud Security Engineer", "Application Security Engineer", "DevSecOps Engineer",
        "Security Architect", "GRC / Compliance Analyst", "Incident Responder (DFIR)", "Threat Intelligence Analyst",
        "Identity & Access (IAM) Engineer",
    ],
    "Cloud & Infrastructure": [
        "Cloud Engineer", "Cloud Architect", "DevOps Engineer", "Site Reliability Engineer (SRE)", "Platform Engineer",
        "Network Engineer", "Systems Administrator", "Database Administrator", "IT Support Specialist",
    ],
    "Emerging Tech": [
        "Blockchain / Web3 Developer", "QA / Test Automation Engineer", "AR/VR Developer", "Robotics Engineer",
        "IoT Engineer", "Quantum Computing Developer",
    ],
    "Design & Content": [
        "UX Designer", "UI / Product Designer", "UX Researcher", "Technical Writer", "Developer Advocate",
    ],
    "Product & Leadership": [
        "Product Manager", "Technical Product Manager", "Technical Program Manager", "Engineering Manager",
        "Solutions Architect", "Scrum Master / Agile Coach", "Head of Engineering / CTO",
    ],
    "Enterprise & Business Tech": [
        "Salesforce Developer", "SAP Consultant", "Business Analyst (IT)", "IT Project Manager", "ERP / CRM Administrator",
        "Power Platform Developer",
    ],
}
DOMAIN_OF_ROLE = {role: cat for cat, roles in ROLES.items() for role in roles}

LEVELS = ["Entry / Graduate", "Junior", "Mid-Level", "Senior", "Staff / Principal", "Lead / Architect"]

COMPANY_TYPES = [
    {"value": "Startup", "hint": "Small team, lots of ownership"},
    {"value": "Scale-up", "hint": "Fast growth, building at scale"},
    {"value": "Big Tech", "hint": "Large, well-known tech companies"},
    {"value": "Enterprise / Banking", "hint": "Established, stable organisations"},
    {"value": "Agency / Consultancy", "hint": "Variety of clients and projects"},
    {"value": "Public Sector / Non-profit", "hint": "Mission-driven work"},
    {"value": "No preference", "hint": "Show me everything"},
]

WORK_MODES = ["Remote", "Hybrid", "On-site", "Open to anything"]

HOURS = [
    {"value": "Under 5 hrs/week", "label": "A little", "hint": "Under 5 hours a week", "hours": 4},
    {"value": "5–10 hrs/week", "label": "Steady", "hint": "5–10 hours a week", "hours": 7.5},
    {"value": "10–20 hrs/week", "label": "Committed", "hint": "10–20 hours a week", "hours": 15},
    {"value": "20+ hrs/week", "label": "All in", "hint": "20+ hours a week", "hours": 25},
]

BUDGETS = ["Free only ($0)"] + [f"Up to ${n:,}" for n in (50, 100, 150, 200, 250, 500, 750, 1000)]

LEARNING_STYLES = [
    {"value": "Learn by building", "hint": "Hands-on projects, coding challenges and real code you can show off"},
    {"value": "Guided courses", "hint": "Step-by-step lessons and recognised certificates"},
    {"value": "A bit of both", "hint": "A balanced mix of courses and projects"},
]

LOCATIONS: dict[str, list[str]] = {
    "Anywhere": ["Remote (worldwide)"],
    "United Kingdom": ["London", "Manchester", "Birmingham", "Edinburgh", "Glasgow", "Bristol", "Leeds", "Cambridge", "Oxford", "Belfast", "Cardiff", "Remote"],
    "United States": ["Remote", "New York", "San Francisco", "Seattle", "Austin", "Boston", "Chicago", "Los Angeles", "Denver", "Atlanta", "Washington DC", "Miami", "Raleigh"],
    "Canada": ["Toronto", "Vancouver", "Montreal", "Ottawa", "Calgary", "Waterloo", "Remote"],
    "Ireland": ["Dublin", "Cork", "Galway", "Remote"],
    "Germany": ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne", "Stuttgart", "Remote"],
    "Netherlands": ["Amsterdam", "Rotterdam", "Eindhoven", "Utrecht", "The Hague", "Remote"],
    "France": ["Paris", "Lyon", "Toulouse", "Nice", "Remote"],
    "Spain": ["Madrid", "Barcelona", "Valencia", "Malaga", "Remote"],
    "Portugal": ["Lisbon", "Porto", "Remote"],
    "Italy": ["Milan", "Rome", "Turin", "Remote"],
    "Switzerland": ["Zurich", "Geneva", "Lausanne", "Remote"],
    "Belgium": ["Brussels", "Antwerp"],
    "Austria": ["Vienna"],
    "Sweden": ["Stockholm", "Gothenburg", "Malmo", "Remote"],
    "Denmark": ["Copenhagen", "Aarhus"],
    "Norway": ["Oslo", "Bergen"],
    "Finland": ["Helsinki", "Espoo"],
    "Estonia": ["Tallinn"],
    "Poland": ["Warsaw", "Krakow", "Wroclaw", "Gdansk", "Remote"],
    "Czech Republic": ["Prague", "Brno"],
    "Romania": ["Bucharest", "Cluj-Napoca"],
    "Turkey": ["Istanbul", "Ankara"],
    "Israel": ["Tel Aviv", "Haifa"],
    "United Arab Emirates": ["Dubai", "Abu Dhabi"],
    "Saudi Arabia": ["Riyadh", "Jeddah"],
    "Qatar": ["Doha"],
    "Egypt": ["Cairo", "Alexandria"],
    "Nigeria": ["Lagos", "Abuja"],
    "Kenya": ["Nairobi"],
    "South Africa": ["Cape Town", "Johannesburg"],
    "Pakistan": ["Lahore", "Karachi", "Islamabad", "Rawalpindi", "Faisalabad", "Remote"],
    "India": ["Bangalore", "Hyderabad", "Pune", "Mumbai", "Delhi NCR", "Chennai", "Gurgaon", "Noida", "Remote"],
    "Bangladesh": ["Dhaka"],
    "Sri Lanka": ["Colombo"],
    "Singapore": ["Singapore"],
    "Malaysia": ["Kuala Lumpur", "Penang"],
    "Indonesia": ["Jakarta"],
    "Philippines": ["Manila", "Cebu"],
    "Vietnam": ["Ho Chi Minh City", "Hanoi"],
    "Japan": ["Tokyo", "Osaka"],
    "South Korea": ["Seoul"],
    "Hong Kong": ["Hong Kong"],
    "Australia": ["Sydney", "Melbourne", "Brisbane", "Perth", "Remote"],
    "New Zealand": ["Auckland", "Wellington"],
    "Brazil": ["São Paulo", "Rio de Janeiro", "Remote"],
    "Mexico": ["Mexico City", "Guadalajara", "Monterrey"],
    "Argentina": ["Buenos Aires"],
    "Colombia": ["Bogotá", "Medellín"],
    "Chile": ["Santiago"],
}


def hours_value(label: str) -> float:
    return next((h["hours"] for h in HOURS if h["value"] == label), 10)


def budget_value(label: str) -> int:
    digits = "".join(ch for ch in label if ch.isdigit())
    return int(digits) if digits else 0


if __name__ == "__main__":
    out = pathlib.Path(__file__).resolve().parents[2] / "frontend" / "lib" / "taxonomy.json"
    out.write_text(json.dumps({"roles": ROLES, "levels": LEVELS, "companyTypes": COMPANY_TYPES, "workModes": WORK_MODES,
                               "hours": HOURS, "budgets": BUDGETS, "learningStyles": LEARNING_STYLES, "locations": LOCATIONS},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {out}")
