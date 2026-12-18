"""Application constants, risk matrix thresholds, and ISO 27001:2022 → SOC 2 mappings."""
from typing import Dict, List, Tuple

APP_NAME = "CyberGRC"
APP_TAGLINE = "ISO 27001:2022 Compliance & Risk Assessment Platform"

ROLES: List[str] = ["Admin", "Assessor", "Auditor"]

# Demo credentials surfaced on the login screen (never used in production).
DEMO_USERS: List[Tuple[str, str, str]] = [
    ("admin", "admin123", "Admin"),
    ("assessor", "assess123", "Assessor"),
    ("auditor", "audit123", "Auditor"),
]

THEMES: List[str] = ["Organizational", "People", "Physical", "Technological"]

CONTROL_STATUSES: List[str] = ["Not Started", "In Progress", "Implemented", "Not Applicable"]
TREATMENTS: List[str] = ["Mitigate", "Accept", "Transfer", "Avoid"]
RISK_STATUSES: List[str] = ["Open", "In Remediation", "Closed"]

# 5x5 risk matrix bands: (min_score, max_score, label, hex_color)
RISK_BANDS: List[Tuple[int, int, str, str]] = [
    (1, 4, "Low", "#2E7D32"),
    (5, 9, "Medium", "#F9A825"),
    (10, 16, "High", "#EF6C00"),
    (17, 25, "Critical", "#C62828"),
]

# Remediation SLA in days by inherent severity
SLA_DAYS: Dict[str, int] = {"Critical": 7, "High": 30, "Medium": 90, "Low": 180}

# All 93 ISO 27001:2022 Annex A controls: (control_id, title, theme, soc2_mapping)
CONTROL_CATALOG: List[Tuple[str, str, str, str]] = [
    # ── Organizational (A.5.1 – A.5.37) ───────────────────────────────────────
    ("A.5.1", "Policies for information security", "Organizational", "CC1.1"),
    ("A.5.2", "Information security roles and responsibilities", "Organizational", "CC1.3"),
    ("A.5.3", "Segregation of duties", "Organizational", "CC6.1"),
    ("A.5.4", "Management responsibilities", "Organizational", "CC1.2"),
    ("A.5.5", "Contact with authorities", "Organizational", "CC7.4"),
    ("A.5.6", "Contact with special interest groups", "Organizational", "CC7.4"),
    ("A.5.7", "Threat intelligence", "Organizational", "CC7.2"),
    ("A.5.8", "Information security in project management", "Organizational", "CC8.1"),
    ("A.5.9", "Inventory of information and other associated assets", "Organizational", "CC6.1"),
    ("A.5.10", "Acceptable use of information and other associated assets", "Organizational", "CC6.7"),
    ("A.5.11", "Return of assets", "Organizational", "CC6.3"),
    ("A.5.12", "Classification of information", "Organizational", "CC6.7"),
    ("A.5.13", "Labelling of information", "Organizational", "CC6.7"),
    ("A.5.14", "Information transfer", "Organizational", "CC6.7"),
    ("A.5.15", "Access control", "Organizational", "CC6.1"),
    ("A.5.16", "Identity management", "Organizational", "CC6.1"),
    ("A.5.17", "Authentication information", "Organizational", "CC6.1"),
    ("A.5.18", "Access rights", "Organizational", "CC6.3"),
    ("A.5.19", "Information security in supplier relationships", "Organizational", "CC9.2"),
    ("A.5.20", "Addressing information security within supplier agreements", "Organizational", "CC9.2"),
    ("A.5.21", "Managing information security in the ICT supply chain", "Organizational", "CC9.2"),
    ("A.5.22", "Monitoring, review and change management of supplier services", "Organizational", "CC9.2"),
    ("A.5.23", "Information security for use of cloud services", "Organizational", "CC9.2"),
    ("A.5.24", "Information security incident management planning and preparation", "Organizational", "CC7.3"),
    ("A.5.25", "Assessment and decision on information security events", "Organizational", "CC7.3"),
    ("A.5.26", "Response to information security incidents", "Organizational", "CC7.4"),
    ("A.5.27", "Learning from information security incidents", "Organizational", "CC7.4"),
    ("A.5.28", "Collection of evidence", "Organizational", "CC7.5"),
    ("A.5.29", "Information security during disruption", "Organizational", "CC9.1"),
    ("A.5.30", "ICT readiness for business continuity", "Organizational", "CC9.1"),
    ("A.5.31", "Legal, statutory, regulatory and contractual requirements", "Organizational", "CC2.1"),
    ("A.5.32", "Intellectual property rights", "Organizational", "CC2.1"),
    ("A.5.33", "Protection of records", "Organizational", "CC6.5"),
    ("A.5.34", "Privacy and protection of PII", "Organizational", "CC2.1"),
    ("A.5.35", "Independent review of information security", "Organizational", "CC4.1"),
    ("A.5.36", "Compliance with policies, rules and standards for information security", "Organizational", "CC4.1"),
    ("A.5.37", "Documented operating procedures", "Organizational", "CC8.1"),
    # ── People (A.6.1 – A.6.8) ────────────────────────────────────────────────
    ("A.6.1", "Screening", "People", "CC1.4"),
    ("A.6.2", "Terms and conditions of employment", "People", "CC1.4"),
    ("A.6.3", "Information security awareness, education and training", "People", "CC1.4"),
    ("A.6.4", "Disciplinary process", "People", "CC1.4"),
    ("A.6.5", "Responsibilities after termination or change of employment", "People", "CC6.3"),
    ("A.6.6", "Confidentiality or non-disclosure agreements", "People", "CC1.4"),
    ("A.6.7", "Remote working", "People", "CC6.7"),
    ("A.6.8", "Information security event reporting", "People", "CC7.3"),
    # ── Physical (A.7.1 – A.7.14) ─────────────────────────────────────────────
    ("A.7.1", "Physical security perimeter", "Physical", "CC6.4"),
    ("A.7.2", "Physical entry", "Physical", "CC6.4"),
    ("A.7.3", "Securing offices, rooms and facilities", "Physical", "CC6.4"),
    ("A.7.4", "Physical security monitoring", "Physical", "CC6.4"),
    ("A.7.5", "Protecting against physical and environmental threats", "Physical", "CC6.4"),
    ("A.7.6", "Working in secure areas", "Physical", "CC6.4"),
    ("A.7.7", "Clear desk and clear screen", "Physical", "CC6.4"),
    ("A.7.8", "Equipment siting and protection", "Physical", "CC6.4"),
    ("A.7.9", "Security of assets off-premises", "Physical", "CC6.4"),
    ("A.7.10", "Storage media", "Physical", "CC6.5"),
    ("A.7.11", "Supporting utilities", "Physical", "CC6.4"),
    ("A.7.12", "Cabling security", "Physical", "CC6.4"),
    ("A.7.13", "Equipment maintenance", "Physical", "CC6.4"),
    ("A.7.14", "Secure disposal or re-use of equipment", "Physical", "CC6.5"),
    # ── Technological (A.8.1 – A.8.34) ────────────────────────────────────────
    ("A.8.1", "User endpoint devices", "Technological", "CC6.1"),
    ("A.8.2", "Privileged access rights", "Technological", "CC6.1"),
    ("A.8.3", "Information access restriction", "Technological", "CC6.1"),
    ("A.8.4", "Access to source code", "Technological", "CC6.1"),
    ("A.8.5", "Secure authentication", "Technological", "CC6.1"),
    ("A.8.6", "Capacity management", "Technological", "CC7.2"),
    ("A.8.7", "Protection against malware", "Technological", "CC6.8"),
    ("A.8.8", "Management of technical vulnerabilities", "Technological", "CC7.1"),
    ("A.8.9", "Configuration management", "Technological", "CC8.1"),
    ("A.8.10", "Information deletion", "Technological", "CC6.5"),
    ("A.8.11", "Data masking", "Technological", "CC6.7"),
    ("A.8.12", "Data leakage prevention", "Technological", "CC6.7"),
    ("A.8.13", "Information backup", "Technological", "CC7.5"),
    ("A.8.14", "Redundancy of information processing facilities", "Technological", "CC7.2"),
    ("A.8.15", "Logging", "Technological", "CC7.2"),
    ("A.8.16", "Monitoring activities", "Technological", "CC7.2"),
    ("A.8.17", "Clock synchronization", "Technological", "CC7.2"),
    ("A.8.18", "Use of privileged utility programs", "Technological", "CC6.1"),
    ("A.8.19", "Installation of software on operational systems", "Technological", "CC8.1"),
    ("A.8.20", "Networks security", "Technological", "CC6.6"),
    ("A.8.21", "Security of network services", "Technological", "CC6.6"),
    ("A.8.22", "Segregation of networks", "Technological", "CC6.6"),
    ("A.8.23", "Web filtering", "Technological", "CC6.6"),
    ("A.8.24", "Use of cryptography", "Technological", "CC6.7"),
    ("A.8.25", "Secure development life cycle", "Technological", "CC8.1"),
    ("A.8.26", "Application security requirements", "Technological", "CC8.1"),
    ("A.8.27", "Secure system architecture and engineering principles", "Technological", "CC8.1"),
    ("A.8.28", "Secure coding", "Technological", "CC8.1"),
    ("A.8.29", "Security testing in development and acceptance", "Technological", "CC8.1"),
    ("A.8.30", "Outsourced development", "Technological", "CC9.2"),
    ("A.8.31", "Separation of development, test and production environments", "Technological", "CC8.1"),
    ("A.8.32", "Change management", "Technological", "CC8.1"),
    ("A.8.33", "Test information", "Technological", "CC8.1"),
    ("A.8.34", "Protection of information systems during audit testing", "Technological", "CC4.1"),
]

assert len(CONTROL_CATALOG) == 93, "Annex A catalog must contain exactly 93 controls."
