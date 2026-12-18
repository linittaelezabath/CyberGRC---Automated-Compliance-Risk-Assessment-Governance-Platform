# CyberGRC — ISO 27001:2022 Compliance & Risk Assessment Platform

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```
On first launch the app creates `cybergrc.db` and seeds 93 Annex A controls, 3 demo users, 12 risks and an initial audit entry.

Demo logins: `admin/admin123`, `assessor/assess123`, `auditor/audit123`

## Tests
```bash
pytest -q
```
