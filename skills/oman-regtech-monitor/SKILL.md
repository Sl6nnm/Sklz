---
name: oman-regtech-monitor
description: Evaluate Omani business compliance readiness, Fawtara e-invoicing deadlines (Decision No. 189/2026), OMR turnover thresholds, and MoCIIP/Maarouf regulatory requirements. Use when analyzing Oman B2B compliance, e-invoicing timelines, or OMR tax/regulatory obligations.
compatibility: Requires Python 3.10+.
---

# Oman RegTech Monitor

Deterministically evaluate Omani business parameters (annual supplies in OMR, VAT status, transaction mix, e-commerce registration) against verified OTA Fawtara Decision No. 189/2026 rules and MoCIIP requirements.

## Workflow
1. Run `python3 skills/oman-regtech-monitor/scripts/compliance_check.py --supplies-omr <amount> --vat-registered <true|false> --b2c <true|false> --ecommerce <true|false>`.
2. Review the deterministic JSON classification (`mandatory_date`, `phase`, `technical_requirements`, `action_items`) alongside `references/fawtara-2026.json`.
3. Present a concise OMR-grounded compliance brief citing exact deadlines and technical specs (`PINT OM v1.0.1`, real-time B2B vs. 24h B2C QR).
