"""Cached fallback data, used when an API key is missing or a live call fails.

Contents:
  SKILL_LEXICON        – skills recognised in CVs
  DOMAIN_SIGNALS       – skills that suggest which career area a CV belongs to
  DOMAIN_BANK          – common market requirements per career area
  ROLE_BANK            – role-specific requirements (merged on top of the domain bank)
  COMPANIES_BY_COUNTRY – realistic local employers for cached job postings
  RESOURCES            – curated courses, certifications, communities and open-source entry points
  PROJECT_IDEAS        – portfolio project ideas per career area
"""
import random

from .taxonomy import DOMAIN_OF_ROLE

CAT = {"H": "Hard Skill", "A": "Architecture", "T": "Tooling", "C": "Certification", "P": "Paradigm", "S": "Soft Skill"}


def _bank(spec: str) -> list[tuple[str, str, int]]:
    """'Python~H~90|Docker~T~60' -> [('Python','Hard Skill',90), ...]"""
    out = []
    for item in spec.split("|"):
        k, c, f = item.strip().split("~")
        out.append((k.strip(), CAT[c], int(f)))
    return out


SKILL_LEXICON = [
    "Python", "Java", "JavaScript", "TypeScript", "Go", "Rust", "C++", "C#", "C", "Kotlin", "Swift", "Ruby", "PHP", "Scala", "R", "Bash",
    "PowerShell", "SQL", "Dart", "Solidity", "MATLAB",
    "React", "Next.js", "Vue", "Angular", "Svelte", "Node.js", "Express", "FastAPI", "Flask", "Django", "Spring Boot", ".NET", "Laravel",
    "Rails", "GraphQL", "gRPC", "REST APIs", "WebSockets", "Tailwind", "HTML", "CSS", "Redux",
    "PostgreSQL", "MySQL", "SQL Server", "Oracle", "MongoDB", "Redis", "Cassandra", "DynamoDB", "Kafka", "RabbitMQ", "Elasticsearch",
    "Snowflake", "BigQuery", "Redshift", "Databricks", "Spark", "Airflow", "dbt", "Tableau", "Power BI", "Looker", "Excel",
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform", "Ansible", "Helm", "ArgoCD", "Linux", "Git", "GitHub Actions",
    "GitLab CI", "Jenkins", "CI/CD", "Nginx", "Serverless", "Lambda",
    "PyTorch", "TensorFlow", "Keras", "scikit-learn", "Pandas", "NumPy", "LangChain", "LlamaIndex", "LLM", "RAG", "Hugging Face",
    "MLflow", "OpenCV", "NLP", "Computer Vision", "Machine Learning", "Deep Learning", "Statistics", "A/B Testing",
    "Prometheus", "Grafana", "Datadog", "Splunk", "SIEM", "Burp Suite", "Metasploit", "Wireshark", "Nmap", "OWASP", "IAM", "Okta",
    "Zero Trust", "Threat Modeling", "Penetration Testing", "Incident Response", "ISO 27001", "SOC 2", "NIST",
    "Microservices", "System Design", "Agile", "Scrum", "Kanban", "Jira", "Confluence",
    "Unity", "Unreal Engine", "Godot", "Ethereum", "Web3", "Selenium", "Playwright", "Cypress", "Jest", "Pytest", "Appium",
    "iOS", "Android", "SwiftUI", "Jetpack Compose", "Flutter", "React Native", "Embedded C", "RTOS", "Arduino", "Raspberry Pi", "ROS",
    "Figma", "Sketch", "Adobe XD", "User Research", "Prototyping", "Wireframing", "Design Systems", "Accessibility",
    "Salesforce", "Apex", "SAP", "ABAP", "ServiceNow", "Dynamics 365", "Power Apps", "Power Automate",
    "Cisco", "TCP/IP", "DNS", "VPN", "Active Directory", "Windows Server", "VMware",
    "Product Management", "Roadmapping", "Stakeholder Management", "Technical Writing", "Public Speaking", "Mentoring",
]

# Skills that point to a career area, used to guess someone's current domain from their CV
DOMAIN_SIGNALS: dict[str, set[str]] = {
    "AI & Data": {"pytorch", "tensorflow", "scikit-learn", "pandas", "numpy", "llm", "rag", "hugging face", "mlflow", "nlp", "spark",
                  "airflow", "machine learning", "deep learning", "tableau", "power bi", "statistics", "dbt"},
    "Security": {"siem", "burp suite", "metasploit", "wireshark", "nmap", "owasp", "penetration testing", "threat modeling",
                 "zero trust", "splunk", "incident response", "iso 27001", "soc 2", "nist"},
    "Cloud & Infrastructure": {"kubernetes", "terraform", "ansible", "helm", "prometheus", "grafana", "jenkins", "argocd", "cisco",
                               "vmware", "windows server", "active directory"},
    "Software Engineering": {"react", "node.js", "typescript", "javascript", "django", "flask", "fastapi", "spring boot", "java",
                             "next.js", "rest apis", "swift", "kotlin", "flutter", "c++"},
    "Design & Content": {"figma", "sketch", "adobe xd", "user research", "prototyping", "wireframing", "design systems",
                         "technical writing"},
    "Product & Leadership": {"product management", "roadmapping", "stakeholder management", "scrum", "jira", "mentoring"},
    "Enterprise & Business Tech": {"salesforce", "apex", "sap", "abap", "servicenow", "dynamics 365", "power apps"},
}

DOMAIN_BANK: dict[str, list[tuple[str, str, int]]] = {
    "AI & Data": _bank("Python~H~92|SQL~H~74|Machine Learning Fundamentals~P~70|Docker~T~58|Cloud ML Platforms (SageMaker / Vertex AI)~T~50|"
                       "Statistics & Experimentation~P~55|Git & Code Review~T~52|Data Visualisation~H~44|Spark~T~38|Airflow~T~34|"
                       "Model Evaluation & Monitoring~P~46|Communicating Insights~S~48|Kubernetes~T~30|Vector Databases~A~36"),
    "Software Engineering": _bank("Git & Code Review~T~70|System Design~A~66|Automated Testing~T~62|CI/CD~T~58|Docker~T~55|"
                                  "AWS / Azure / GCP~T~52|REST & GraphQL APIs~A~56|SQL Databases~H~54|Performance Optimisation~P~42|"
                                  "Agile Delivery~S~48|Observability & Logging~T~36|Security Best Practices~P~38|Mentoring & Code Quality~S~34"),
    "Security": _bank("Networking (TCP/IP, DNS, VPC)~H~68|Linux Hardening~H~58|Python Scripting~H~60|Threat Modeling~P~55|"
                      "Incident Response~P~54|SIEM (Splunk / Sentinel)~T~52|Cloud Security (AWS / Azure)~A~58|OWASP Top 10~H~50|"
                      "Identity & Access Management~A~52|Security+ / CySA+ / CISSP~C~48|Risk Communication~S~42|Vulnerability Management~T~46|"
                      "Zero Trust Architecture~A~40"),
    "Cloud & Infrastructure": _bank("Linux~H~78|AWS~H~72|Terraform~T~66|Kubernetes~T~64|CI/CD (GitHub Actions / GitLab)~T~62|"
                                    "Networking~H~58|Python / Bash Scripting~H~60|Observability (Prometheus / Grafana)~T~50|"
                                    "Azure / GCP~H~44|Incident Management & On-call~P~46|GitOps (ArgoCD / Flux)~P~34|"
                                    "Cost Optimisation (FinOps)~P~30|Cross-team Collaboration~S~40"),
    "Emerging Tech": _bank("Python~H~58|Git & Code Review~T~56|C++~H~40|System Design~A~44|Automated Testing~T~46|Linux~H~42|"
                           "CI/CD~T~40|Cloud Platforms~T~36|Prototyping & Experimentation~P~44|Agile Delivery~S~40|Technical Documentation~S~32"),
    "Design & Content": _bank("Figma~T~84|User Research~P~62|Prototyping~H~66|Design Systems~A~54|Accessibility (WCAG)~H~50|"
                              "Interaction Design~H~56|Usability Testing~P~52|Storytelling & Presentation~S~58|Portfolio of Case Studies~P~60|"
                              "Collaboration with Engineers~S~50|Basic HTML/CSS~H~34|Analytics & A/B Testing~T~32"),
    "Product & Leadership": _bank("Roadmapping & Prioritisation~P~80|Stakeholder Management~S~78|Data-Driven Decisions (SQL / Analytics)~H~60|"
                                  "Agile / Scrum~T~66|System Design Literacy~A~56|OKRs & Metrics~P~52|Written Communication (PRDs / RFCs)~S~58|"
                                  "Hiring & People Leadership~S~48|Cloud Architecture Basics~A~42|Customer Discovery~P~50|Budget & Vendor Management~S~30|"
                                  "Jira / Confluence~T~44"),
    "Enterprise & Business Tech": _bank("Requirements Gathering~P~70|Stakeholder Management~S~68|SQL~H~52|Process Mapping (BPMN)~T~50|"
                                        "Agile / Scrum~T~56|Excel & Reporting~T~54|Integration & APIs~A~44|Data Migration~P~40|"
                                        "Change Management~S~42|Jira / Confluence~T~46|User Training & Documentation~S~44"),
}

ROLE_BANK: dict[str, list[tuple[str, str, int]]] = {k: _bank(v) for k, v in {
    # AI & Data
    "AI/ML Engineer": "PyTorch~H~80|Deep Learning~P~72|MLOps (MLflow / Kubeflow)~T~58|Feature Engineering~H~54|Model Deployment (FastAPI / Triton)~A~56|scikit-learn~H~52",
    "GenAI / LLM Engineer": "LLM APIs (OpenAI / Anthropic / Gemini)~T~84|RAG Pipelines~A~80|Vector Databases~A~70|Prompt Engineering~P~66|LLM Evaluation~P~58|LangChain / LlamaIndex~T~56|Fine-tuning (LoRA)~H~40",
    "AI Agent Engineer": "Agent Frameworks (LangGraph / Pydantic AI)~T~78|Tool Calling & MCP~A~74|LLM APIs~T~82|RAG Pipelines~A~62|Evaluation & Guardrails~P~60|TypeScript~H~44",
    "Data Scientist": "Statistics & Hypothesis Testing~P~82|Pandas~H~76|scikit-learn~H~70|A/B Testing~P~62|Data Storytelling~S~58|R~H~30|Causal Inference~P~36",
    "Data Engineer": "Spark~T~74|Airflow~T~70|dbt~T~58|Data Warehousing (Snowflake / BigQuery)~A~76|Kafka / Streaming~A~54|Data Modeling~A~62|Data Quality Testing~P~44",
    "Data Analyst": "Excel / Google Sheets~T~78|SQL~H~88|Tableau / Power BI~T~76|Data Storytelling~S~66|Statistics Basics~P~52|Python (Pandas)~H~48",
    "Analytics Engineer": "dbt~T~86|SQL~H~92|Data Modeling (Kimball)~A~72|Snowflake / BigQuery~T~70|Looker / Semantic Layers~T~48|Data Testing~P~52",
    "Business Intelligence (BI) Developer": "Power BI / DAX~T~82|SQL Server / T-SQL~H~76|Tableau~T~56|Data Warehousing~A~62|ETL (SSIS / ADF)~T~54|Dashboard Design~P~58",
    "MLOps Engineer": "MLflow / Kubeflow~T~74|Kubernetes~T~70|Model Serving~A~66|Feature Stores~A~44|CI/CD for ML~T~62|Model Monitoring & Drift~P~56|Terraform~T~46",
    "Computer Vision Engineer": "OpenCV~T~76|PyTorch~H~78|CNNs & Vision Transformers~P~66|Object Detection (YOLO)~H~60|Edge Deployment (ONNX / TensorRT)~A~48|Data Annotation Pipelines~P~38",
    "NLP Engineer": "Transformers / Hugging Face~T~82|PyTorch~H~70|Text Classification & NER~H~60|LLM Fine-tuning~H~52|Embeddings & Semantic Search~A~58|Evaluation Metrics~P~46",
    "AI Research Scientist": "Research Publications~P~70|PyTorch / JAX~H~78|Deep Learning Theory~P~72|Experiment Design~P~60|Distributed Training~A~46|Mathematics (Linear Algebra, Probability)~P~66",
    # Software Engineering
    "Frontend Engineer": "TypeScript~H~86|React~H~80|Next.js~T~56|CSS / Tailwind~H~64|Accessibility (WCAG)~H~46|Frontend Testing (Jest / Playwright)~T~54|Web Performance~P~48",
    "Backend Engineer": "Python / Go / Java~H~80|PostgreSQL~H~68|Microservices~A~60|Message Queues (Kafka / RabbitMQ)~A~48|Redis / Caching~A~50|API Design~A~66",
    "Full-Stack Engineer": "TypeScript~H~84|React~H~76|Node.js~H~70|PostgreSQL~H~60|Next.js~T~52|Authentication (OAuth / JWT)~A~46",
    "iOS Developer": "Swift~H~92|SwiftUI~T~76|UIKit~T~60|Xcode & Instruments~T~54|Core Data~T~40|App Store Release~P~46|Combine / Async-Await~H~50",
    "Android Developer": "Kotlin~H~92|Jetpack Compose~T~76|Coroutines & Flow~H~60|Android Architecture (MVVM)~A~62|Room / Retrofit~T~52|Play Store Release~P~42",
    "Cross-Platform Mobile Developer": "Flutter / Dart~T~70|React Native~T~66|TypeScript~H~58|Mobile CI/CD (Fastlane)~T~44|Native Modules~H~40|State Management~A~56",
    "Systems / Embedded Engineer": "C / C++~H~90|RTOS~T~60|Embedded Linux~H~58|Microcontrollers (ARM Cortex)~H~62|Debugging (JTAG / Oscilloscope)~T~50|Communication Protocols (SPI, I2C, CAN)~H~56",
    "Firmware Engineer": "Embedded C~H~92|Bootloaders~H~48|Microcontrollers~H~70|Low-Power Design~P~44|Hardware Bring-up~P~52|Python Test Automation~T~40",
    "Game Developer": "Unity / C#~T~74|Unreal Engine / C++~T~58|Game Physics & Math~P~56|Shaders / Graphics~H~44|Multiplayer Networking~A~40|Performance Profiling~P~50",
    "API / Integration Engineer": "REST & OpenAPI~A~84|Webhooks & Event-Driven Design~A~62|iPaaS (MuleSoft / Boomi)~T~44|OAuth 2.0~A~60|API Gateways~T~52|Node.js / Java~H~56",
    "Desktop Application Developer": "C# / .NET~H~76|WPF / WinUI~T~56|Electron~T~44|C++ / Qt~T~42|Installer & Update Tooling~T~38|UI Performance~P~40",
    # Security
    "SOC Analyst": "SIEM (Splunk / Sentinel)~T~86|Log Analysis~H~78|Alert Triage~P~74|MITRE ATT&CK~P~64|EDR Tools (CrowdStrike / Defender)~T~60|CompTIA Security+~C~58|Phishing Analysis~H~50",
    "Penetration Tester": "Burp Suite~T~82|Metasploit~T~66|Web App Testing (OWASP)~H~80|Active Directory Attacks~H~62|Report Writing~S~60|OSCP~C~58|Scripting (Python / Bash)~H~56",
    "Cloud Security Engineer": "Kubernetes Security (CKS)~C~70|AWS IAM & Zero Trust~A~78|Terraform / IaC Scanning~T~70|Cloud Security Posture (CSPM)~A~64|Container Security~H~58|AWS Security Specialty~C~46",
    "Application Security Engineer": "SAST / DAST (Semgrep, ZAP)~T~76|Secure Code Review~H~78|Threat Modeling~P~64|OWASP ASVS~H~54|Dependency Scanning (SCA)~T~58|Bug Bounty Triage~P~38",
    "DevSecOps Engineer": "CI/CD Security Gates~T~78|Container Scanning (Trivy)~T~66|Secrets Management (Vault)~T~62|IaC Security (Checkov)~T~58|Kubernetes~T~64|Policy as Code (OPA)~A~44",
    "Security Architect": "Security Architecture Frameworks (SABSA / TOGAF)~A~60|Zero Trust Architecture~A~76|Cloud Security Design~A~72|Risk Assessment~P~66|CISSP~C~62|Executive Communication~S~58",
    "GRC / Compliance Analyst": "ISO 27001~C~80|SOC 2~C~66|NIST CSF~P~62|Risk Registers~T~58|Policy Writing~S~64|Audit Coordination~P~56|GDPR~H~50",
    "Incident Responder (DFIR)": "Digital Forensics (Volatility / Autopsy)~T~72|Incident Handling~P~82|Malware Analysis~H~58|Threat Hunting~P~62|Log & Memory Analysis~H~66|GCIH~C~44",
    "Threat Intelligence Analyst": "MITRE ATT&CK~P~80|OSINT~H~70|Threat Actor Tracking~P~62|STIX / TAXII / MISP~T~52|Intelligence Reporting~S~68|Malware Basics~H~46",
    "Identity & Access (IAM) Engineer": "Okta / Entra ID~T~80|SAML / OIDC / OAuth~A~76|Privileged Access (CyberArk)~T~54|Identity Governance (SailPoint)~T~50|Active Directory~T~62|Zero Trust~A~56",
    # Cloud & Infrastructure
    "Cloud Engineer": "AWS Core Services (EC2, S3, VPC, IAM)~H~84|Terraform~T~70|Serverless (Lambda)~A~52|AWS Solutions Architect Associate~C~56|Cloud Networking~H~60|Python Automation~H~54",
    "Cloud Architect": "Multi-account / Landing Zones~A~70|Well-Architected Framework~A~74|Hybrid & Multi-cloud~A~58|AWS SA Professional~C~56|Cost Governance~P~52|Executive Communication~S~54",
    "DevOps Engineer": "Kubernetes~T~80|Terraform~T~78|CI/CD Pipelines~T~82|Docker~T~76|Helm~T~50|Monitoring & Alerting~T~58",
    "Site Reliability Engineer (SRE)": "SLOs & Error Budgets~P~76|Incident Management & Postmortems~P~72|Kubernetes~T~74|Observability (Prometheus / Grafana / OTel)~T~70|Go / Python~H~62|Capacity Planning~P~48",
    "Platform Engineer": "Internal Developer Platforms (Backstage)~A~64|Kubernetes~T~82|GitOps (ArgoCD)~P~62|Terraform~T~70|Developer Experience~P~54|Service Mesh~A~40",
    "Network Engineer": "Routing & Switching (BGP, OSPF)~H~82|Cisco / Juniper~T~70|CCNA / CCNP~C~66|Firewalls (Palo Alto / Fortinet)~T~60|SD-WAN~A~48|Network Automation (Python / Ansible)~T~46",
    "Systems Administrator": "Windows Server & Active Directory~T~78|Linux Administration~H~72|Virtualisation (VMware / Hyper-V)~T~60|Backup & Recovery~P~56|PowerShell~H~58|Microsoft 365 Admin~T~54",
    "Database Administrator": "PostgreSQL / MySQL Administration~H~76|SQL Server / Oracle~T~62|Query Tuning~P~70|Backup, Replication & HA~A~66|Cloud Databases (RDS / Azure SQL)~T~56|Security & Auditing~P~44",
    "IT Support Specialist": "Troubleshooting~P~86|Windows & macOS~T~78|Ticketing (ServiceNow / Jira SD)~T~62|Microsoft 365 / Google Workspace~T~66|Networking Basics~H~58|CompTIA A+~C~56|Customer Service~S~70",
    # Emerging Tech
    "Blockchain / Web3 Developer": "Solidity~H~84|Smart Contract Security~P~66|Ethereum / EVM~T~74|Foundry / Hardhat~T~62|Web3.js / Ethers.js~T~56|DeFi Protocols~P~44",
    "QA / Test Automation Engineer": "Playwright / Cypress~T~76|Selenium~T~58|API Testing (Postman)~T~66|Test Strategy~P~62|CI Integration~T~56|ISTQB~C~44|Performance Testing (k6)~T~38",
    "AR/VR Developer": "Unity / C#~T~80|XR Interaction Toolkit~T~58|3D Math~P~62|Meta Quest / Vision Pro SDKs~T~54|Shaders~H~42|Performance on Mobile GPUs~P~46",
    "Robotics Engineer": "ROS 2~T~82|C++~H~74|Kinematics & Control~P~66|SLAM & Perception~A~58|Simulation (Gazebo / Isaac)~T~52|Embedded Systems~H~48",
    "IoT Engineer": "MQTT~T~70|Embedded C~H~66|Edge Computing~A~56|AWS IoT / Azure IoT~T~58|Sensors & Protocols (BLE, LoRa)~H~54|Device Security~P~46",
    "Quantum Computing Developer": "Qiskit / Cirq~T~78|Linear Algebra~P~80|Quantum Algorithms~P~70|Python~H~84|Quantum Error Correction~P~42|Research Literacy~S~50",
    # Design & Content
    "UX Designer": "Wireframing~H~78|User Journeys~P~66|Information Architecture~A~58|Usability Testing~P~64",
    "UI / Product Designer": "Visual Design~H~80|Design Systems~A~70|Motion & Micro-interactions~H~48|Responsive Design~H~62",
    "UX Researcher": "Interview Techniques~H~80|Survey Design~H~62|Research Synthesis~P~72|Quantitative Methods~P~50|Research Ops~T~40",
    "Technical Writer": "Docs-as-Code (Markdown / Git)~T~76|API Documentation (OpenAPI)~H~66|Information Architecture~A~58|Static Site Generators~T~46|Editing & Style Guides~S~70",
    "Developer Advocate": "Public Speaking~S~78|Technical Content Creation~S~80|Sample Apps & Demos~H~70|Community Building~S~66|Developer Experience Feedback~P~56|Social & Video~T~48",
    # Product & Leadership
    "Product Manager": "Product Discovery~P~78|User Research~P~60|Product Analytics (Amplitude / Mixpanel)~T~58|Go-to-Market~P~50|Prioritisation Frameworks~P~66",
    "Technical Product Manager": "API & Platform Products~A~62|Technical Specs~S~66|Working with Engineering~S~72|Product Analytics~T~56|Developer Experience~P~46",
    "Technical Program Manager": "Program Planning & Dependencies~P~80|Risk Management~P~66|Cross-team Coordination~S~78|Release Management~P~56|Technical Fluency~A~60",
    "Engineering Manager": "People Management & 1:1s~S~84|Hiring & Interviewing~S~70|Delivery Management~P~72|Technical Strategy~A~58|Performance Reviews~S~56|Coaching~S~60",
    "Solutions Architect": "Cloud Architecture (AWS / Azure)~A~80|Pre-sales & Demos~P~62|Solution Design Docs~S~66|Integration Patterns~A~60|AWS SA Associate / Professional~C~58|Customer Workshops~S~54",
    "Scrum Master / Agile Coach": "Scrum & Kanban~T~88|Facilitation~S~80|PSM I / CSM~C~66|Team Coaching~S~70|Agile Metrics~P~52|SAFe~C~38",
    "Head of Engineering / CTO": "Technical Strategy~A~84|Org Design~S~70|Budgeting~S~58|Architecture Governance~A~62|Board & Executive Communication~S~66|Security & Compliance Oversight~P~48",
    # Enterprise & Business Tech
    "Salesforce Developer": "Apex~H~84|Lightning Web Components~T~74|Salesforce Platform Developer I~C~66|SOQL~H~68|Salesforce Flows~T~60|Integration (REST / Platform Events)~A~50",
    "SAP Consultant": "SAP S/4HANA~T~82|ABAP~H~56|SAP FI/CO or MM/SD~H~66|SAP Fiori~T~44|Business Process Knowledge~P~70|SAP Certification~C~52",
    "Business Analyst (IT)": "User Stories & Acceptance Criteria~H~78|Process Mapping~T~66|UML / Use Cases~T~50|ECBA / CBAP~C~40|Data Analysis (SQL / Excel)~H~58|Workshop Facilitation~S~62",
    "IT Project Manager": "Project Planning (MS Project / Jira)~T~74|PMP / PRINCE2~C~66|Risk & Issue Management~P~70|Budget Tracking~S~58|Vendor Management~S~52|Agile / Waterfall Hybrid~P~56",
    "ERP / CRM Administrator": "Dynamics 365 / Salesforce Admin~T~78|User & Role Management~H~66|Data Imports & Cleansing~P~58|Reports & Dashboards~T~62|Workflow Automation~T~56|Admin Certification~C~48",
    "Power Platform Developer": "Power Apps~T~82|Power Automate~T~78|Dataverse~T~62|Power BI~T~56|PL-200 / PL-400~C~50|SharePoint~T~48",
}.items()}


def bank_for(role: str) -> list[tuple[str, str, int]]:
    domain = DOMAIN_OF_ROLE.get(role, "Software Engineering")
    seen, merged = set(), []
    for k, c, f in ROLE_BANK.get(role, []) + [(k, c, int(f * 0.85)) for k, c, f in DOMAIN_BANK[domain]]:
        if k.lower() not in seen:
            seen.add(k.lower())
            merged.append((k, c, f))
    return merged


GLOBAL_COMPANIES = ["Stripe", "Datadog", "Cloudflare", "Shopify", "Atlassian", "GitLab", "Canonical", "Elastic", "Spotify", "Booking.com",
                    "Snowflake", "HashiCorp", "Automattic", "Zapier", "Toptal", "Deel", "Remote.com", "Doist", "Wise", "Revolut",
                    "Microsoft", "Google", "Amazon", "Meta", "Salesforce", "IBM", "Accenture", "Thoughtworks", "EPAM", "Globant"]

COMPANIES_BY_COUNTRY: dict[str, list[str]] = {
    "United Kingdom": ["Monzo", "Revolut", "Deliveroo", "Wise", "Ocado Technology", "Arm", "DeepMind", "Darktrace", "Starling Bank", "BBC", "Sky", "Barclays", "HSBC", "Auto Trader", "Skyscanner"],
    "United States": ["Stripe", "Airbnb", "Databricks", "OpenAI", "Anthropic", "Netflix", "Uber", "Palantir", "CrowdStrike", "JPMorgan Chase", "Capital One", "Salesforce", "Microsoft", "Amazon", "Google"],
    "Canada": ["Shopify", "Wealthsimple", "Cohere", "RBC", "TD Bank", "Lightspeed", "Clio", "Ada", "1Password", "Hootsuite"],
    "Ireland": ["Intercom", "Stripe", "Workhuman", "Fenergo", "Google Dublin", "Meta Dublin", "Salesforce Dublin", "Workday"],
    "Germany": ["SAP", "Zalando", "Delivery Hero", "N26", "Celonis", "Personio", "Siemens", "Trade Republic", "HelloFresh", "Bosch"],
    "Netherlands": ["Adyen", "Booking.com", "ASML", "Mollie", "Picnic", "ING", "Bunq", "Elastic", "MessageBird", "Philips"],
    "France": ["Doctolib", "BlaBlaCar", "Mistral AI", "Datadog Paris", "Criteo", "Qonto", "Back Market", "Dassault Systèmes", "Ubisoft", "Ledger"],
    "Spain": ["Glovo", "Cabify", "Wallapop", "Typeform", "Factorial", "BBVA", "Santander Tech", "Idealista", "Travelperk", "Revolut Madrid"],
    "Poland": ["Allegro", "Brainly", "DocPlanner", "LiveChat", "CD Projekt", "Revolut Kraków", "Google Warsaw", "Netguru", "STX Next", "Synerise"],
    "Pakistan": ["Systems Limited", "Arbisoft", "10Pearls", "NetSol Technologies", "Afiniti", "Careem", "Bazaar", "Tintash", "Motive (KeepTruckin)", "Jazz", "Folio3", "VentureDive", "Devsinc", "Contour Software", "Securiti.ai"],
    "India": ["Infosys", "TCS", "Flipkart", "Razorpay", "Zomato", "Swiggy", "Freshworks", "Zoho", "PhonePe", "CRED", "Paytm", "Wipro", "Meesho", "Postman", "BrowserStack"],
    "United Arab Emirates": ["Careem", "Noon", "Talabat", "Emirates NBD", "G42", "Kitopi", "Tabby", "Property Finder", "Anghami", "e&"],
    "Saudi Arabia": ["Tamara", "Jahez", "STC", "Aramco Digital", "Lean Technologies", "Salla", "Foodics", "Mozn", "Elm", "NEOM"],
    "Singapore": ["Grab", "Sea Group", "Shopee", "Lazada", "GovTech", "DBS", "Ninja Van", "Carousell", "PropertyGuru", "ByteDance"],
    "Australia": ["Atlassian", "Canva", "Afterpay", "SafetyCulture", "Airwallex", "Culture Amp", "REA Group", "Xero", "Commonwealth Bank", "Envato"],
    "Nigeria": ["Flutterwave", "Paystack", "Andela", "Interswitch", "Moniepoint", "Kuda", "Opay", "Piggyvest", "Helium Health", "Seamless HR"],
    "Brazil": ["Nubank", "iFood", "Mercado Livre", "QuintoAndar", "Stone", "PicPay", "VTEX", "Creditas", "Loft", "Itaú"],
    "Sweden": ["Spotify", "Klarna", "King", "Ericsson", "Northvolt", "Tink", "Volvo Cars", "Epidemic Sound", "Truecaller", "Kry"],
    "Japan": ["Rakuten", "Mercari", "LINE Yahoo", "SmartNews", "Sony", "Indeed Tokyo", "Preferred Networks", "Money Forward", "Woven by Toyota", "PayPay"],
    "Israel": ["Wiz", "Check Point", "Monday.com", "Wix", "Fiverr", "SentinelOne", "Snyk", "CyberArk", "Mobileye", "JFrog"],
    "Egypt": ["Swvl", "Fawry", "Instabug", "Paymob", "Vezeeta", "Valu", "Breadfast", "MaxAB", "Thndr", "Halan"],
    "Kenya": ["Safaricom", "M-KOPA", "Twiga Foods", "Cellulant", "Andela Nairobi", "Sendy", "Copia", "Kopo Kopo"],
    "South Africa": ["Takealot", "Yoco", "Naspers", "Discovery", "Entelect", "Luno", "Investec", "Standard Bank"],
}

TITLE_PATTERNS = ["{level} {role}", "{role}", "{level} {role} ({mode})", "{role} — {domain}", "{level} {role}, Platform Team",
                  "{level} {role} (Contract)", "{role} II", "{level} {role}, Growth"]


def synthetic_jobs(role: str, level: str, country: str, location: str, n: int, seed: int) -> list[dict]:
    """Realistic cached postings built from the role's requirement bank."""
    rng = random.Random(seed)
    bank = bank_for(role)
    companies = COMPANIES_BY_COUNTRY.get(country, GLOBAL_COMPANIES) if country else GLOBAL_COMPANIES
    domain = DOMAIN_OF_ROLE.get(role, "Software Engineering")
    jobs = []
    for _ in range(n):
        reqs = [k for k, _, f in bank if rng.randint(0, 100) < f]
        title = rng.choice(TITLE_PATTERNS).format(level=level.split(" /")[0], role=role, mode=rng.choice(["Remote", "Hybrid"]), domain=domain)
        jobs.append({
            "title": title, "company": rng.choice(companies), "location": location,
            "description": f"We're hiring a {level} {role}. What you'll need: " + "; ".join(reqs) + ". 3+ years of experience preferred.",
            "url": "", "source": "cached",
        })
    return jobs


def R(type_, title, provider, cost, url, *tags):
    return {"type": type_, "title": title, "provider": provider, "cost": cost, "url": url, "tags": list(tags)}


RESOURCES: dict[str, list[dict]] = {
    "AI & Data": [
        R("Course", "Machine Learning Specialization", "DeepLearning.AI / Coursera", "$49/mo", "https://www.coursera.org/specializations/machine-learning-introduction", "machine learning", "scikit-learn", "statistics"),
        R("Course", "Practical Deep Learning for Coders", "fast.ai", "$0", "https://course.fast.ai/", "pytorch", "deep learning", "computer vision"),
        R("Course", "Hugging Face LLM Course", "Hugging Face", "$0", "https://huggingface.co/learn/llm-course", "llm", "transformers", "nlp", "fine-tuning"),
        R("Course", "DeepLearning.AI Short Courses (RAG, Agents, Evals)", "DeepLearning.AI", "$0", "https://www.deeplearning.ai/short-courses/", "rag", "agent", "llm", "evaluation", "vector"),
        R("Course", "Kaggle Learn (Python, SQL, ML, Pandas)", "Kaggle", "$0", "https://www.kaggle.com/learn", "pandas", "sql", "python", "data visualisation"),
        R("Course", "MLOps Zoomcamp", "DataTalks.Club", "$0", "https://github.com/DataTalksClub/mlops-zoomcamp", "mlops", "mlflow", "model serving", "monitoring"),
        R("Course", "Data Engineering Zoomcamp", "DataTalks.Club", "$0", "https://github.com/DataTalksClub/data-engineering-zoomcamp", "spark", "airflow", "kafka", "data warehousing", "dbt"),
        R("Course", "Google Data Analytics Certificate", "Google / Coursera", "$49/mo", "https://www.coursera.org/professional-certificates/google-data-analytics", "sql", "tableau", "excel", "data storytelling"),
        R("Course", "dbt Fundamentals", "dbt Labs", "$0", "https://learn.getdbt.com/", "dbt", "data modeling", "analytics"),
        R("Certification", "Databricks Data Engineer Associate", "Databricks", "$200", "https://www.databricks.com/learn/certification", "spark", "data warehousing"),
        R("Certification", "AWS Certified Machine Learning Engineer – Associate", "AWS", "$150", "https://aws.amazon.com/certification/certified-machine-learning-engineer-associate/", "sagemaker", "mlops", "cloud ml"),
        R("Certification", "Google Cloud Professional ML Engineer", "Google Cloud", "$200", "https://cloud.google.com/learn/certification/machine-learning-engineer", "vertex", "mlops"),
        R("Certification", "Microsoft Power BI Data Analyst (PL-300)", "Microsoft", "$165", "https://learn.microsoft.com/en-us/credentials/certifications/data-analyst-associate/", "power bi", "dax"),
        R("Community / Event", "Kaggle Competitions", "Kaggle", "$0", "https://www.kaggle.com/competitions", "machine learning", "feature engineering"),
        R("Community / Event", "PyData meetups & conferences", "NumFOCUS", "$0", "https://pydata.org/", "python", "data"),
        R("Open Source", "Contribute to Hugging Face Transformers (good first issues)", "GitHub", "$0", "https://github.com/huggingface/transformers/issues?q=is%3Aopen+label%3A%22Good+First+Issue%22", "transformers", "pytorch"),
        R("Open Source", "Contribute to LangChain", "GitHub", "$0", "https://github.com/langchain-ai/langchain", "langchain", "rag", "agent"),
    ],
    "Software Engineering": [
        R("Course", "Full Stack Open", "University of Helsinki", "$0", "https://fullstackopen.com/en/", "react", "node.js", "typescript", "graphql", "testing"),
        R("Course", "The Odin Project", "The Odin Project", "$0", "https://www.theodinproject.com/", "javascript", "html", "css", "react"),
        R("Course", "CS50: Introduction to Computer Science", "Harvard", "$0", "https://cs50.harvard.edu/x/", "c", "python", "fundamentals"),
        R("Course", "System Design Primer", "GitHub (donnemartin)", "$0", "https://github.com/donnemartin/system-design-primer", "system design", "microservices", "caching", "api design"),
        R("Course", "Frontend Masters Learning Paths", "Frontend Masters", "$39/mo", "https://frontendmasters.com/", "react", "typescript", "web performance", "css"),
        R("Course", "100 Days of SwiftUI", "Hacking with Swift", "$0", "https://www.hackingwithswift.com/100/swiftui", "swift", "swiftui", "ios"),
        R("Course", "Android Developer Courses (Compose)", "Google", "$0", "https://developer.android.com/courses", "kotlin", "jetpack compose", "android"),
        R("Course", "Exercism Language Tracks", "Exercism", "$0", "https://exercism.org/", "go", "rust", "python", "java", "c++"),
        R("Course", "Playwright Testing Docs", "Microsoft", "$0", "https://playwright.dev/docs/intro", "testing", "playwright"),
        R("Certification", "Meta Front-End Developer Certificate", "Meta / Coursera", "$49/mo", "https://www.coursera.org/professional-certificates/meta-front-end-developer", "react", "javascript"),
        R("Certification", "AWS Certified Developer – Associate", "AWS", "$150", "https://aws.amazon.com/certification/certified-developer-associate/", "aws", "serverless", "cloud"),
        R("Community / Event", "Devpost Hackathons", "Devpost", "$0", "https://devpost.com/hackathons", "prototyping"),
        R("Community / Event", "Major League Hacking (MLH) Events", "MLH", "$0", "https://mlh.io/", "hackathon"),
        R("Community / Event", "Hacktoberfest", "DigitalOcean", "$0", "https://hacktoberfest.com/", "open source", "git"),
        R("Open Source", "Find a first issue on Good First Issue", "goodfirstissue.dev", "$0", "https://goodfirstissue.dev/", "git", "code review"),
    ],
    "Security": [
        R("Course", "PortSwigger Web Security Academy", "PortSwigger", "$0", "https://portswigger.net/web-security", "owasp", "burp", "web app testing", "secure code"),
        R("Course", "TryHackMe SOC Level 1 Path", "TryHackMe", "$0 - $14/mo", "https://tryhackme.com/path/outline/soclevel1", "siem", "log analysis", "alert triage", "phishing"),
        R("Course", "TryHackMe DevSecOps Path", "TryHackMe", "$0 - $14/mo", "https://tryhackme.com/path/outline/devsecops", "ci/cd security", "container", "iac"),
        R("Course", "Hack The Box Academy", "Hack The Box", "$0 - $18/mo", "https://academy.hackthebox.com/", "active directory", "penetration", "metasploit"),
        R("Course", "Practical Ethical Hacking", "TCM Security", "$30", "https://academy.tcm-sec.com/p/practical-ethical-hacking-the-complete-course", "penetration", "active directory", "networking"),
        R("Course", "flAWS & flAWS2 Cloud Security Challenges", "flaws.cloud", "$0", "http://flaws.cloud/", "aws iam", "cloud security"),
        R("Course", "Blue Team Labs Online", "Security Blue Team", "$0", "https://blueteamlabs.online/", "forensics", "incident", "threat hunting"),
        R("Certification", "ISC2 Certified in Cybersecurity (CC)", "ISC2", "$0 - $50", "https://www.isc2.org/certifications/cc", "fundamentals", "risk"),
        R("Certification", "CompTIA Security+", "CompTIA", "$404", "https://www.comptia.org/certifications/security", "security+", "fundamentals"),
        R("Certification", "Certified Kubernetes Security Specialist (CKS)", "Linux Foundation", "$445", "https://training.linuxfoundation.org/certification/certified-kubernetes-security-specialist/", "kubernetes", "container"),
        R("Certification", "AWS Certified Security – Specialty", "AWS", "$300", "https://aws.amazon.com/certification/certified-security-specialty/", "aws", "cloud security", "iam"),
        R("Community / Event", "picoCTF", "Carnegie Mellon University", "$0", "https://picoctf.org/", "ctf", "scripting"),
        R("Community / Event", "CTFtime: find upcoming CTFs", "CTFtime", "$0", "https://ctftime.org/", "ctf", "penetration"),
        R("Community / Event", "Join your local OWASP Chapter", "OWASP", "$0", "https://owasp.org/chapters/", "owasp", "threat modeling"),
        R("Community / Event", "Security BSides events", "BSides", "$0", "http://www.securitybsides.com/", "community"),
        R("Open Source", "Contribute rules to Prowler (cloud security scanner)", "GitHub", "$0", "https://github.com/prowler-cloud/prowler", "cspm", "aws", "cloud security"),
        R("Open Source", "Contribute to OWASP projects", "OWASP", "$0", "https://owasp.org/projects/", "owasp", "appsec"),
    ],
    "Cloud & Infrastructure": [
        R("Course", "AWS Skill Builder (free tier)", "AWS", "$0", "https://skillbuilder.aws/", "aws", "cloud"),
        R("Course", "Google Cloud Skills Boost", "Google Cloud", "$0", "https://www.cloudskillsboost.google/", "gcp", "cloud"),
        R("Course", "Microsoft Learn: Azure", "Microsoft", "$0", "https://learn.microsoft.com/en-us/training/azure/", "azure", "cloud"),
        R("Course", "Kubernetes the Hard Way", "Kelsey Hightower", "$0", "https://github.com/kelseyhightower/kubernetes-the-hard-way", "kubernetes", "networking"),
        R("Course", "HashiCorp Terraform Tutorials", "HashiCorp", "$0", "https://developer.hashicorp.com/terraform/tutorials", "terraform", "iac"),
        R("Course", "The Cloud Resume Challenge", "Forrest Brazeal", "$0", "https://cloudresumechallenge.dev/", "aws", "ci/cd", "serverless", "terraform"),
        R("Course", "Linux Journey", "linuxjourney.com", "$0", "https://linuxjourney.com/", "linux", "bash"),
        R("Course", "Google SRE Books (free online)", "Google", "$0", "https://sre.google/books/", "slo", "incident", "observability"),
        R("Course", "DevOps Roadmap", "roadmap.sh", "$0", "https://roadmap.sh/devops", "devops", "ci/cd"),
        R("Certification", "Microsoft Azure Fundamentals (AZ-900)", "Microsoft", "$99", "https://learn.microsoft.com/en-us/credentials/certifications/azure-fundamentals/", "azure"),
        R("Certification", "HashiCorp Terraform Associate", "HashiCorp", "$70", "https://developer.hashicorp.com/certifications/infrastructure-automation", "terraform"),
        R("Certification", "AWS Solutions Architect – Associate", "AWS", "$150", "https://aws.amazon.com/certification/certified-solutions-architect-associate/", "aws", "architecture"),
        R("Certification", "Certified Kubernetes Administrator (CKA)", "Linux Foundation", "$445", "https://training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/", "kubernetes"),
        R("Certification", "CompTIA Network+", "CompTIA", "$369", "https://www.comptia.org/certifications/network", "networking"),
        R("Certification", "Cisco CCNA", "Cisco", "$300", "https://www.cisco.com/site/us/en/learn/training-certifications/certifications/enterprise/ccna/index.html", "routing", "cisco", "networking"),
        R("Community / Event", "CNCF community groups & KubeCon", "CNCF", "$0", "https://community.cncf.io/", "kubernetes", "community"),
        R("Open Source", "Find CNCF good first issues (CLOTributor)", "CNCF", "$0", "https://clotributor.dev/", "kubernetes", "go"),
    ],
    "Emerging Tech": [
        R("Course", "Cyfrin Updraft (Solidity & smart contract security)", "Cyfrin", "$0", "https://updraft.cyfrin.io/", "solidity", "smart contract", "foundry"),
        R("Course", "Solidity by Example", "Community", "$0", "https://solidity-by-example.org/", "solidity", "ethereum"),
        R("Course", "Unity Learn Pathways", "Unity", "$0", "https://learn.unity.com/", "unity", "xr", "3d"),
        R("Course", "ROS 2 Documentation & Tutorials", "Open Robotics", "$0", "https://docs.ros.org/", "ros", "robotics", "slam"),
        R("Course", "IBM Quantum Learning", "IBM", "$0", "https://learning.quantum.ibm.com/", "qiskit", "quantum"),
        R("Course", "Arduino Docs & Tutorials", "Arduino", "$0", "https://docs.arduino.cc/", "embedded", "sensors", "iot"),
        R("Course", "Playwright Testing Docs", "Microsoft", "$0", "https://playwright.dev/", "playwright", "testing"),
        R("Certification", "ISTQB Certified Tester Foundation", "ISTQB", "$250", "https://www.istqb.org/", "istqb", "test strategy"),
        R("Community / Event", "ETHGlobal Hackathons", "ETHGlobal", "$0", "https://ethglobal.com/events", "ethereum", "web3"),
        R("Community / Event", "Meta Horizon developer resources", "Meta", "$0", "https://developers.meta.com/horizon/", "meta quest", "xr"),
        R("Open Source", "Contribute to Qiskit", "GitHub", "$0", "https://github.com/Qiskit/qiskit", "qiskit", "quantum"),
        R("Open Source", "Good First Issue finder", "goodfirstissue.dev", "$0", "https://goodfirstissue.dev/", "git"),
    ],
    "Design & Content": [
        R("Course", "Google UX Design Certificate", "Google / Coursera", "$49/mo", "https://www.coursera.org/professional-certificates/google-ux-design", "wireframing", "prototyping", "user research", "figma"),
        R("Course", "Nielsen Norman Group articles & videos", "NN/g", "$0", "https://www.nngroup.com/articles/", "usability", "user research", "information architecture"),
        R("Course", "Interaction Design Foundation", "IxDF", "$16/mo", "https://www.interaction-design.org/", "interaction design", "accessibility", "design systems"),
        R("Course", "Laws of UX", "Jon Yablonski", "$0", "https://lawsofux.com/", "interaction design", "visual design"),
        R("Course", "Google Technical Writing Courses", "Google", "$0", "https://developers.google.com/tech-writing", "technical writing", "documentation", "editing"),
        R("Course", "Figma Help Center & tutorials", "Figma", "$0", "https://help.figma.com/", "figma", "design systems", "prototyping"),
        R("Community / Event", "Daily UI Challenge", "Daily UI", "$0", "https://www.dailyui.co/", "visual design", "portfolio"),
        R("Community / Event", "Write the Docs community", "Write the Docs", "$0", "https://www.writethedocs.org/", "docs-as-code", "technical writing"),
        R("Community / Event", "Share case studies on Behance", "Adobe", "$0", "https://www.behance.net/", "portfolio", "storytelling"),
        R("Open Source", "Open Source Design: help OSS projects with design", "opensourcedesign.net", "$0", "https://opensourcedesign.net/", "collaboration with engineers", "design"),
    ],
    "Product & Leadership": [
        R("Course", "Shape Up (free book)", "Basecamp", "$0", "https://basecamp.com/shapeup", "roadmapping", "prioritisation"),
        R("Course", "StaffEng: stories & guides", "staffeng.com", "$0", "https://staffeng.com/", "technical strategy", "leadership"),
        R("Course", "Google Project Management Certificate", "Google / Coursera", "$49/mo", "https://www.coursera.org/professional-certificates/google-project-management", "program planning", "risk"),
        R("Course", "Lenny's Newsletter (product craft)", "Lenny Rachitsky", "$0", "https://www.lennysnewsletter.com/", "product discovery", "metrics", "growth"),
        R("Course", "The Manager's Path (book)", "O'Reilly", "$30", "https://www.oreilly.com/library/view/the-managers-path/9781491973882/", "people management", "coaching"),
        R("Certification", "Professional Scrum Master I (PSM I)", "Scrum.org", "$200", "https://www.scrum.org/assessments/professional-scrum-master-i-certification", "scrum", "agile"),
        R("Certification", "Professional Scrum Product Owner I (PSPO I)", "Scrum.org", "$200", "https://www.scrum.org/assessments/professional-scrum-product-owner-i-certification", "product", "prioritisation"),
        R("Certification", "AWS Solutions Architect – Associate", "AWS", "$150", "https://aws.amazon.com/certification/certified-solutions-architect-associate/", "cloud architecture", "solution design"),
        R("Community / Event", "ProductTank meetups", "Mind the Product", "$0", "https://www.mindtheproduct.com/producttank/", "product", "community"),
        R("Community / Event", "LeadDev events & articles", "LeadDev", "$0 - $$$", "https://leaddev.com/", "engineering leadership"),
        R("Open Source", "Help maintain the roadmap/docs of an OSS project", "goodfirstissue.dev", "$0", "https://goodfirstissue.dev/", "written communication"),
    ],
    "Enterprise & Business Tech": [
        R("Course", "Salesforce Trailhead", "Salesforce", "$0", "https://trailhead.salesforce.com/", "apex", "salesforce", "flows", "lightning"),
        R("Course", "SAP Learning", "SAP", "$0", "https://learning.sap.com/", "sap", "s/4hana", "abap"),
        R("Course", "Microsoft Learn: Power Platform", "Microsoft", "$0", "https://learn.microsoft.com/en-us/training/powerplatform/", "power apps", "power automate", "dataverse"),
        R("Course", "Microsoft Learn: Power BI", "Microsoft", "$0", "https://learn.microsoft.com/en-us/training/powerplatform/power-bi", "power bi", "reports"),
        R("Course", "Google Project Management Certificate", "Google / Coursera", "$49/mo", "https://www.coursera.org/professional-certificates/google-project-management", "project planning", "risk"),
        R("Certification", "Salesforce Platform Developer I", "Salesforce", "$200", "https://trailhead.salesforce.com/credentials/platformdeveloperi", "apex", "salesforce"),
        R("Certification", "Microsoft Power BI Data Analyst (PL-300)", "Microsoft", "$165", "https://learn.microsoft.com/en-us/credentials/certifications/data-analyst-associate/", "power bi"),
        R("Certification", "PMI Certified Associate in Project Management (CAPM)", "PMI", "$300", "https://www.pmi.org/certifications/certified-associate-capm", "pmp", "project planning"),
        R("Certification", "IIBA ECBA (Entry Certificate in Business Analysis)", "IIBA", "$250 - $400", "https://www.iiba.org/business-analysis-certifications/ecba/", "ecba", "requirements"),
        R("Community / Event", "Trailblazer Community Groups", "Salesforce", "$0", "https://trailblazercommunitygroups.com/", "salesforce", "community"),
        R("Open Source", "Contribute to Salesforce open-source samples", "GitHub", "$0", "https://github.com/trailheadapps", "lightning web components", "apex"),
    ],
}

PROJECT_IDEAS: dict[str, list[tuple[str, str]]] = {
    "AI & Data": [
        ("Chat-with-your-docs assistant (RAG) with source citations and an evaluation dashboard", "Live demo + GitHub repo with eval results"),
        ("End-to-end ML pipeline: train, track (MLflow), serve with FastAPI, monitor drift", "Deployed API + architecture diagram"),
        ("Public dataset deep-dive with an interactive dashboard and written insights", "Dashboard link + blog post"),
        ("Streaming data pipeline: Kafka → Spark → warehouse → dbt models", "Repo with data lineage diagram"),
        ("Fine-tune a small open model for a niche task and publish it on Hugging Face", "Model card + benchmark table"),
    ],
    "Software Engineering": [
        ("Production-style SaaS app with auth, payments (test mode) and CI/CD", "Live URL + repo with test coverage badge"),
        ("High-throughput API with caching, rate limiting and load-test results", "Repo + k6 load-test report"),
        ("Real-time collaborative app using WebSockets", "Live demo + architecture write-up"),
        ("Mobile app published to TestFlight / Play internal testing", "Store link + demo video"),
        ("Rebuild a popular CLI tool in a new language and benchmark it", "Repo + benchmark README"),
    ],
    "Security": [
        ("Automated AWS IAM & S3 misconfiguration scanner in Python", "Public repo + list of detection rules"),
        ("Home SOC lab: SIEM + detection rules mapped to MITRE ATT&CK", "Lab write-up with screenshots"),
        ("Vulnerable-by-design web app plus a full pentest report", "Report PDF + remediation guide"),
        ("CI pipeline with SAST, dependency scanning and container scanning gates", "Repo + before/after findings"),
        ("Incident response playbook and tabletop exercise for a fictional company", "Published playbook"),
    ],
    "Cloud & Infrastructure": [
        ("Multi-environment infrastructure on AWS with Terraform modules and remote state", "Repo + architecture diagram"),
        ("Kubernetes platform with GitOps (ArgoCD), autoscaling and observability", "Repo + Grafana dashboard screenshots"),
        ("Self-healing service with SLOs, alerts and a written postmortem", "SLO doc + postmortem"),
        ("Cost-optimisation audit of a sample cloud account with savings report", "Report with % savings"),
        ("Homelab network with VLANs, VPN and automated config backups", "Network diagram + Ansible repo"),
    ],
    "Emerging Tech": [
        ("Audited smart contract with full test suite and a simple dApp front-end", "Repo + test coverage"),
        ("End-to-end test automation framework for a public web app", "Repo + CI test report"),
        ("Small XR experience deployed to a headset or WebXR", "Demo video"),
        ("ROS 2 robot simulation that maps a room and navigates", "Simulation video + repo"),
        ("IoT sensor network streaming to a cloud dashboard", "Live dashboard + hardware photos"),
    ],
    "Design & Content": [
        ("End-to-end case study: research → wireframes → tested prototype", "Portfolio case study"),
        ("Mini design system with tokens, components and documentation", "Figma file + docs site"),
        ("Accessibility audit and redesign of a public website", "Before/after report"),
        ("Developer docs site for an open-source project (docs-as-code)", "Live docs + merged PR"),
        ("Technical talk or video tutorial on a tool you love", "Recording + slides"),
    ],
    "Product & Leadership": [
        ("Product teardown and 6-month roadmap for a real app", "Public write-up"),
        ("Run a discovery sprint: interviews, opportunity tree and prototype", "Case study"),
        ("Metrics dashboard and OKR set for a side project", "Dashboard + OKR doc"),
        ("Engineering-team operating model: rituals, hiring loop and career ladder", "Published handbook"),
        ("Solution architecture proposal for a fictional enterprise migration", "Architecture doc + diagram"),
    ],
    "Enterprise & Business Tech": [
        ("Salesforce app with custom objects, Apex triggers and Lightning components", "Trailhead playground + repo"),
        ("Automate a manual business process with Power Automate and measure time saved", "Demo video + process map"),
        ("Requirements pack (user stories, BPMN, acceptance criteria) for a real problem", "Portfolio document"),
        ("ERP data migration plan with cleansing scripts and validation reports", "Plan + scripts"),
        ("Executive dashboard in Power BI on a public dataset", "Published report"),
    ],
}
