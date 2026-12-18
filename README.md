# CyberGRC

### Automated ISO 27001:2022 Compliance, Risk Assessment & Governance Platform

**Turn complex compliance workflows into a centralized, automated, and auditor-ready experience.**

CyberGRC is a Python-powered Governance, Risk & Compliance (GRC) platform designed to simplify ISO 27001:2022 implementation, automate security evidence assessments, manage organizational risks, and generate professional audit-ready reports.

Built for security engineers, GRC professionals, compliance teams, and organizations preparing for ISO 27001 certification.

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?logo=streamlit&logoColor=white](https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?logo=streamlit\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/SQLAlchemy-2.0%2B-D71F00?logo=sqlalchemy&logoColor=white](https://img.shields.io/badge/SQLAlchemy-2.0%2B-D71F00?logo=sqlalchemy\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/ISO-27001%3A2022-00599C](https://img.shields.io/badge/ISO-27001%3A2022-00599C)" />
&#x20; \<img src="[https://img.shields.io/badge/License-MIT-green.svg](https://img.shields.io/badge/License-MIT-green.svg)" />
&#x20; \<img src="[https://img.shields.io/badge/Tests-pytest-blue](https://img.shields.io/badge/Tests-pytest-blue)" />
\</p>

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Why CyberGRC?](#-why-cybergrc)
- [Key Features](#-key-features)
- [Role-Based Access Control](#-role-based-access-control)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Installation & Setup](#-installation--setup)
- [Demo Credentials](#-demo-credentials)
- [Application Walkthrough](#-application-walkthrough)
- [Risk Assessment Engine](#-risk-assessment-engine)
- [Evidence Automation](#-evidence-automation)
- [Reports & Exports](#-reports--exports)
- [Database Design](#-database-design)
- [Testing](#-testing)
- [Configuration](#-configuration)
- [Project Structure](#-project-structure)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [Security Considerations](#-security-considerations)
- [License](#-license)

---

## 📌 Overview

CyberGRC provides a centralized workspace for managing the core activities involved in an ISO 27001:2022 compliance program.

Instead of maintaining disconnected spreadsheets, manually calculating risk scores, collecting screenshots, and preparing repetitive audit documentation, CyberGRC brings these workflows together in one application.

### What CyberGRC delivers

- **93 ISO 27001:2022 Annex A controls** preconfigured with SOC 2 Trust Services mapping.
- **Automated risk assessment** using a 5×5 likelihood and impact matrix.
- **Statement of Applicability (SoA)** management with control effectiveness tracking.
- **Security evidence ingestion** for AWS IAM, Okta, and GitHub export formats.
- **Residual risk calculations** based on control effectiveness.
- **Role-based access control** for Admin, Assessor, and Auditor.
- **Immutable-by-application audit history** for tracking changes.
- **Excel and PDF reporting** for compliance reviews and audit preparation.
- **Preconfigured demo environment** featuring a fictional company, Acme FinTech.

### Design philosophy

| Principle       | Implementation                  |
| --------------- | ------------------------------- |
| Simplicity      | Streamlit-based interface       |
| Automation      | Rule-based evidence assessment  |
| Traceability    | Append-only audit logging       |
| Accountability  | Role-based permissions          |
| Portability     | Local SQLite database           |
| Audit readiness | Structured XLSX and PDF reports |

**No cloud infrastructure required. No external database required. No complex deployment process.**

The application runs locally using SQLite.

---

## 🎯 Why CyberGRC?

Traditional compliance management often involves disconnected spreadsheets, manual assessments, and repetitive reporting.

CyberGRC addresses these challenges through automation and centralized compliance management.

| Common Challenge                          | CyberGRC Solution                            |
| ----------------------------------------- | -------------------------------------------- |
| Manually maintained SoA spreadsheets      | Centralized control management               |
| Inconsistent risk calculations            | Automated inherent and residual risk scoring |
| Manual evidence verification              | Rule-based security evidence assessment      |
| Repetitive audit documentation            | One-click Excel and PDF exports              |
| Limited change visibility                 | Append-only audit history                    |
| Unrestricted access to compliance records | Role-based permissions                       |
| Difficulty tracking remediation deadlines | SLA monitoring and overdue risk tracking     |

---

## ✨ Key Features

### 1. Statement of Applicability (SoA)

Manage all 93 ISO 27001:2022 Annex A controls through a centralized interface.

Features include:

- Control identification and classification.
- Organizational applicability tracking.
- Implementation status management.
- Control effectiveness scoring (0.0–1.0).
- Control ownership assignment.
- Implementation justifications.
- Evidence notes.
- SOC 2 Trust Services mapping.
- Audit history for control modifications.

### 2. Enterprise Risk Register

Identify, assess, prioritize, and manage organizational security risks.

Each risk includes:

- Asset identification.
- Threat and vulnerability descriptions.
- Linked ISO 27001 controls.
- Inherent likelihood and impact.
- Residual likelihood and impact.
- Risk severity classification.
- Risk treatment strategy.
- Risk ownership.
- Remediation status.
- SLA due dates.

Supported treatment strategies:

- Mitigate
- Accept
- Transfer
- Avoid

### 3. Automated Evidence Assessment

Upload security evidence in JSON or CSV format and evaluate it using predefined assessment rules.

Supported integrations and formats:

| Source  | Format | Assessment                                                      |
| ------- | ------ | --------------------------------------------------------------- |
| AWS IAM | JSON   | MFA, root account security, stale access keys, privileged users |
| AWS IAM | CSV    | Column-based security checks                                    |
| Okta    | JSON   | Extensible parser architecture                                  |
| GitHub  | JSON   | Extensible parser architecture                                  |

Assessment results can be synchronized with corresponding Annex A controls.

### 4. Interactive Security Dashboard

Get an overview of your organization's compliance posture.

Dashboard capabilities include:

- Overall compliance percentage.
- Control implementation statistics.
- Annex A theme breakdown.
- Risk distribution.
- Interactive 5×5 risk heatmap.
- Overdue remediation tracking.
- High-priority security gaps.

### 5. Audit Logging

Maintain a centralized history of changes made within the application.

The audit log captures:

- Timestamp.
- Username.
- Entity type.
- Entity identifier.
- Modified field.
- Previous value.
- Updated value.

Audit records are designed to be append-only through the application interface.

### 6. Automated Reporting

Generate professional compliance reports without manually preparing spreadsheets or executive summaries.

Supported formats:

- Excel (`.xlsx`)
- PDF (`.pdf`)

---

## 🔐 Role-Based Access Control

CyberGRC implements three application roles to separate administrative, assessment, and audit responsibilities.

| Capability                     | Admin | Assessor | Auditor |
| ------------------------------ | :---: | :------: | :-----: |
| View dashboard                 |   ✅   |     ✅    |    ✅    |
| View SoA                       |   ✅   |     ✅    |    ✅    |
| View risk register             |   ✅   |     ✅    |    ✅    |
| Export Excel reports           |   ✅   |     ✅    |    ✅    |
| Export PDF reports             |   ✅   |     ✅    |    ✅    |
| Edit controls                  |   ✅   |     ✅    |    ❌    |
| Manage risks                   |   ✅   |     ✅    |    ❌    |
| Upload evidence                |   ✅   |     ✅    |    ❌    |
| Synchronize assessment results |   ✅   |     ✅    |    ❌    |
| View audit log                 |   ✅   |     ✅    |    ✅    |
| Manage users                   |   ✅   |     ❌    |    ❌    |

**Auditor mode:** Provides read-only access to compliance information and reporting functionality.

---

## 🏗️ System Architecture

CyberGRC follows a layered architecture that separates presentation, business logic, and persistence.

```text
                 ┌──────────────────────────┐
                 │      Streamlit UI        │
                 │                          │
                 │ Login | Dashboard | SoA   │
                 │ Risks | Automation       │
                 │ Audit Log | Reports      │
                 └────────────┬─────────────┘
                              │
                 ┌────────────▼─────────────┐
                 │      Service Layer       │
                 │                          │
                 │ Authentication           │
                 │ Risk Assessment Engine   │
                 │ Evidence Parser          │
                 │ Report Generator         │
                 └────────────┬─────────────┘
                              │
                 ┌────────────▼─────────────┐
                 │    Persistence Layer     │
                 │                          │
                 │ SQLAlchemy ORM           │
                 │ SQLite Database          │
                 │ Audit Logging            │
                 └──────────────────────────┘
```

### Architecture Highlights

- **Presentation Layer:** Streamlit handles authentication, navigation, dashboards, and user interactions.
- **Service Layer:** Contains reusable business logic for risk calculations, authentication, evidence processing, and reporting.
- **Persistence Layer:** SQLAlchemy manages database operations and ORM models.
- **Database:** SQLite provides lightweight local persistence.

---

## 🧰 Technology Stack

| Component            | Technology      | Purpose                         |
| -------------------- | --------------- | ------------------------------- |
| Programming Language | Python 3.10+    | Application development         |
| Frontend             | Streamlit       | Interactive web interface       |
| ORM                  | SQLAlchemy 2.0+ | Database management             |
| Database             | SQLite          | Local data persistence          |
| Data Processing      | Pandas          | Data manipulation               |
| Visualization        | Plotly          | Interactive charts and heatmaps |
| Authentication       | bcrypt          | Password hashing                |
| Excel Reporting      | OpenPyXL        | Formatted workbooks             |
| PDF Reporting        | ReportLab       | Executive reports               |
| Testing              | pytest          | Automated testing               |

---

## 🚀 Installation & Setup

### Prerequisites

Ensure the following are installed:

- Python 3.10 or later
- pip
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/<your-handle>/cybergrc.git

cd cybergrc
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment:

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows**

```powershell
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Launch CyberGRC

```bash
streamlit run app.py
```

### Step 5: Access the Application

Open your browser:

```text
http://localhost:8501
```

On the first launch, the application initializes the SQLite database and seeds the demo environment with:

- 93 ISO 27001:2022 Annex A controls.
- 3 demo user accounts.
- 12 sample organizational risks.
- Initial audit log entry.

No manual database setup is required.

---

## 🔑 Demo Credentials

Use the following credentials to explore the application.

| Username | Password  | Role              |
| -------- | --------- | ----------------- |
| admin    | admin123  | Administrator     |
| assessor | assess123 | Security Assessor |
| auditor  | audit123  | External Auditor  |

> ⚠️ These credentials are intended exclusively for local demonstration. Change or disable default accounts before any real deployment.

---

## 🧭 Application Walkthrough

Explore the complete compliance workflow using the preconfigured Acme FinTech demo environment.

**Step 1 — Authentication**

Log in using the Assessor account to access the compliance management workspace.

**Step 2 — Security Dashboard**

Review overall compliance posture, control implementation statistics, risk distribution, and the interactive risk heatmap.

**Step 3 — Statement of Applicability**

Navigate to the SoA module and explore the 93 Annex A controls.

Modify a control such as `A.5.17 – Authentication information` and observe the corresponding audit entry.

**Step 4 — Risk Assessment**

Create a new risk associated with `A.8.2 – Privileged access rights`.

Set the inherent likelihood and impact to 5×5 and observe the residual risk calculation.

**Step 5 — Evidence Automation**

Load the sample AWS IAM report and execute the predefined security assessment rules.

Review the results and synchronize the findings with the corresponding Annex A controls.

**Step 6 — Audit History**

Navigate to the Audit Log to review recorded changes, timestamps, users, and updated values.

**Step 7 — Auditor Perspective**

Log out and sign in using the Auditor account.

Verify that compliance information is accessible while modification functionality is restricted.

**Step 8 — Generate Reports**

Navigate to the dashboard export functionality and generate:

- `cybergrc_report.xlsx`
- `cybergrc_summary.pdf`

---

## 🧮 Risk Assessment Engine

CyberGRC implements a 5×5 risk assessment model.

### Inherent Risk Calculation

Inherent risk is calculated using likelihood and impact.

```text
Inherent Risk = Likelihood × Impact
```

Both variables use a scale from 1 to 5.

Maximum possible score: 25.

### Risk Severity Classification

| Risk Score | Severity    |
| ---------- | ----------- |
| 1–4        | 🟢 Low      |
| 5–9        | 🟡 Medium   |
| 10–16      | 🟠 High     |
| 17–25      | 🔴 Critical |

### Residual Risk Calculation

Residual risk is calculated using the effectiveness of the associated security control.

```python
residual_likelihood = max(
    1,
    round(inherent_likelihood * (1 - 0.6 * effectiveness))
)

residual_impact = max(
    1,
    round(inherent_impact * (1 - 0.4 * effectiveness))
)
```

Where:

- `inherent_likelihood`: Initial likelihood score.
- `inherent_impact`: Initial impact score.
- `effectiveness`: Linked control effectiveness between 0.0 and 1.0.

A fully effective control reduces the calculated likelihood and impact according to the configured reduction factors.

Residual scores can also be manually overridden by authorized users, with the override recorded in the audit log.

### SLA Management

Remediation deadlines are assigned based on inherent risk severity.

| Severity | Default SLA |
| -------- | ----------: |
| Critical |      7 days |
| High     |     30 days |
| Medium   |     90 days |
| Low      |    180 days |

This enables teams to prioritize remediation based on organizational risk exposure.

---

## 🤖 Evidence Automation

CyberGRC includes a rule-based evidence assessment engine for evaluating exported security configuration data.

### AWS IAM Assessment

The sample AWS IAM dataset demonstrates checks for:

| Security Check            | Assessment                                      |
| ------------------------- | ----------------------------------------------- |
| MFA coverage              | Checks whether coverage meets the 95% threshold |
| Root account MFA          | Verifies root account MFA configuration         |
| Stale access keys         | Identifies keys older than 90 days              |
| Privileged user inventory | Evaluates privileged account information        |

### Control Mapping

Assessment findings can synchronize with:

- `A.5.15` – Access control
- `A.5.17` – Authentication information
- `A.5.18` – Access rights
- `A.8.2` – Privileged access rights
- `A.8.5` – Secure authentication

### Extending Evidence Parsers

New evidence sources can be integrated through the parser service.

Implement a source-specific function:

```python
def parse_source(data) -> dict:
    return {
        "source": "custom_source",
        "metrics": {},
        "checks": [],
        "overall_pass": True
    }
```

Register the parser in:

```text
services/evidence_parser.py
```

The existing assessment and synchronization workflow can then be reused.

---

## 📊 Reports & Exports

CyberGRC generates two primary reporting artifacts.

### Excel Report

`cybergrc_report.xlsx`

The workbook contains four worksheets:

| Worksheet                  | Description                                                                |
| -------------------------- | -------------------------------------------------------------------------- |
| Executive Summary          | Compliance percentage, control statistics, risk counters, and overdue SLAs |
| Statement of Applicability | Complete Annex A control inventory with status formatting                  |
| Risk Register              | Inherent and residual scores, severity, linked controls, and SLA dates     |
| Audit Log                  | Latest 1,000 change records                                                |

### Executive PDF

`cybergrc_summary.pdf`

Includes:

- Overall compliance percentage.
- Annex A theme breakdown.
- Top five critical gaps.
- Overdue remediation items.

Both export formats are available to all three application roles.

---

## 🗄️ Database Design

The application uses SQLAlchemy ORM models backed by SQLite.

### Core Entities

| Entity   | Purpose                                               |
| -------- | ----------------------------------------------------- |
| User     | User accounts, password hashes, and roles             |
| Control  | Annex A control information and implementation status |
| Risk     | Risk assessment and remediation information           |
| AuditLog | Historical record of application changes              |

### Simplified Relationship Diagram

```text
┌──────────┐        ┌───────────┐
│   User   │        │  Control  │
└──────────┘        └─────┬─────┘
                          │
                          │ 1:N
                          │
                    ┌─────▼─────┐
                    │   Risk    │
                    └───────────┘

┌──────────┐
│ AuditLog │
└──────────┘
```

### Audit Log Structure

The audit log records:

- `timestamp`
- `username`
- `entity_type`
- `entity_id`
- `field_changed`
- `old_value`
- `new_value`

Audit entries are append-only through the application's normal interface.

---

## 🧪 Testing

CyberGRC uses pytest to validate core business logic.

Run the test suite:

```bash
pytest -q
```

### Test Coverage

| Test Module           | Coverage                                                                                     |
| --------------------- | -------------------------------------------------------------------------------------------- |
| `test_risk_engine.py` | Risk scoring, severity classification, residual calculations, SLA windows, overdue detection |
| `test_parser.py`      | MFA assessment, stale-key detection, root MFA rules, JSON parsing                            |

The supplied test suite contains 12 tests covering the risk engine and evidence parser.

Core tests operate on pure functions without requiring database access.

---

## ⚙️ Configuration

Application configuration is centralized in:

```text
config.py
```

| Configuration      | Default                                               | Purpose               |
| ------------------ | ----------------------------------------------------- | --------------------- |
| `RISK_BANDS`       | 1–4, 5–9, 10–16, 17–25                                | Risk severity         |
| `SLA_DAYS`         | 7, 30, 90, 180                                        | Remediation deadlines |
| `CONTROL_CATALOG`  | 93 controls                                           | Annex A inventory     |
| `CONTROL_STATUSES` | Not Started, In Progress, Implemented, Not Applicable | SoA workflow          |
| `TREATMENTS`       | Mitigate, Accept, Transfer, Avoid                     | Risk treatment        |
| `DEMO_USERS`       | 3 accounts                                            | Demo authentication   |

Configuration changes can be made centrally without modifying individual application views.

---

## 📁 Project Structure

```text
cybergrc/
│
├── app.py
├── config.py
├── requirements.txt
│
├── database/
│   ├── db.py
│   ├── models.py
│   └── seed.py
│
├── services/
│   ├── auth.py
│   ├── risk_engine.py
│   ├── evidence_parser.py
│   └── exporter.py
│
├── views/
│   ├── dashboard.py
│   ├── soa_controls.py
│   ├── risk_register.py
│   ├── automation.py
│   └── audit_log.py
│
├── tests/
│   ├── test_risk_engine.py
│   └── test_parser.py
│
└── sample_data/
    └── sample_aws_iam.json
```

---

## 🛣️ Roadmap

The following enhancements are planned for future releases.

- [ ] CSV importer for existing Statement of Applicability spreadsheets.
- [ ] Additional compliance frameworks, including NIST CSF 2.0 and SOC 2 CC1–CC9.
- [ ] Scheduled evidence ingestion using cron or GitHub Actions.
- [ ] Multi-tenant architecture for consulting organizations.
- [ ] Evidence attachment management and PDF evidence packs.
- [ ] PostgreSQL support with Alembic migrations.
- [ ] Enterprise SSO and OIDC authentication.
- [ ] Slack and Microsoft Teams notification integrations.
- [ ] Advanced compliance analytics and trend reporting.

---

## 🤝 Contributing

Contributions, feature requests, and suggestions are welcome!

Areas where contributions are particularly valuable:

- New cloud security evidence parsers.
- Additional compliance framework mappings.
- Risk assessment enhancements.
- Reporting improvements.
- Automated testing.
- Documentation improvements.

### Contribution Workflow

1. Fork the repository.
2. Create a feature branch.

```bash
git checkout -b feat/new-evidence-parser
```

3. Implement your changes.
4. Add or update tests.
5. Run the test suite.

```bash
pytest -q
```

6. Submit a Pull Request with a clear description of your changes.

### Development Principles

- Keep the audit log append-only through application workflows.
- Prefer reusable and testable service functions.
- Follow existing architecture and coding conventions.
- Never commit passwords, API keys, or other secrets.
- Include tests for new business logic.

---

## 🔒 Security Considerations

CyberGRC is a compliance management and demonstration platform, not a certified security product or a guarantee of ISO 27001 certification.

Before using it in a production environment, consider:

- Replacing default demo credentials.
- Implementing production-grade session management.
- Enforcing HTTPS and secure deployment configuration.
- Restricting access to the SQLite database and uploaded evidence.
- Reviewing role enforcement and authorization boundaries.
- Implementing protected backups and database recovery.
- Using a production database where appropriate.
- Strengthening audit-log integrity with database-level protections.
- Reviewing evidence handling and sensitive-data retention.

**Important:** Application-level append-only logging does not, by itself, guarantee tamper-proof or cryptographically immutable audit records.

ISO 27001 certification requires organizational processes, documented evidence, effective implementation, and independent audit activities beyond the functionality of this application.

---

## 📜 License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

CyberGRC builds upon the work and standards of:

- **ISO/IEC 27001:2022** – Information Security Management Systems.
- **AICPA SOC 2** – Trust Services Criteria.
- **Streamlit** – Interactive Python applications.
- **SQLAlchemy** – Python SQL toolkit and ORM.
- **Plotly** – Interactive data visualization.
- **Pandas** – Data analysis and manipulation.

---

## 📬 Contact & Feedback

Found a bug or have an idea for improvement?

- Open a [GitHub Issue](../../issues).
- Submit a [Pull Request](../../pulls).
- Start a GitHub Discussion.

For security vulnerabilities, please use a private reporting channel rather than disclosing sensitive details in public issues. Configure a private security contact before publishing the repository.

---

\<p align="center">
&#x20; \<b>🛡️ CyberGRC\</b>
&#x20; \<br/>
&#x20; \<i>Making security compliance smarter, simpler, and more transparent.\</i>
&#x20; \<br/>\<br/>
&#x20; Built for security professionals who believe compliance should be automated, not buried in spreadsheets.
\</p>
