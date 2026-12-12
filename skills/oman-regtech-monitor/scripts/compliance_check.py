#!/usr/bin/env python3
import argparse, json
from typing import Any

THRESHOLD_OMR = 5_000_000.0

def evaluate_compliance(supplies_omr: float, vat_registered: bool, has_b2c: bool, is_ecommerce: bool) -> dict[str, Any]:
    actions: list[str] = []
    if not vat_registered:
        phase = "Exempt / Out of Scope"
        mandatory_date = None
        actions.append("Monitor annual taxable supplies against Oman VAT registration threshold (OMR 38,500 mandatory / OMR 19,250 voluntary).")
    elif supplies_omr > THRESHOLD_OMR:
        phase = "Phase 1 Mandatory (OTA Decision No. 189/2026)"
        mandatory_date = "2027-04-01"
        actions.extend([
            "Appoint an OTA-accredited Fawtara Service Provider via fawtara.taxoman.gov.om.",
            "Map ERP billing fields to PINT OM Billing v1.0.1 (XML UBL 2.1 / PDF/A-3) for real-time B2B clearance.",
            "Configure 10-year tamper-evident digital invoice archiving."
        ])
    else:
        phase = "Phase 2 Mandatory (OTA Decision No. 189/2026)"
        mandatory_date = "2027-10-01"
        actions.extend([
            "Select an OTA-accredited Service Provider or PINT OM v1.0.1 compliant invoicing middleware ahead of Q3 2027.",
            "Ensure all e-invoices capture buyer/supplier VATIN, line-level tax categories, and 10-year digital retention."
        ])

    if vat_registered and has_b2c:
        actions.append("Enable 24-hour B2C e-invoice reporting and mandatory QR code generation on customer receipts.")
    if is_ecommerce:
        actions.append("Verify commercial registration activity and Maarouf Oman online store listing with MoCIIP.")

    return {
        "jurisdiction": "Sultanate of Oman",
        "annual_supplies_omr": round(supplies_omr, 3),
        "threshold_omr": THRESHOLD_OMR,
        "vat_registered": vat_registered,
        "fawtara_phase": phase,
        "mandatory_go_live": mandatory_date,
        "technical_spec": "Peppol 5-Corner / PINT OM v1.0.1" if vat_registered else "N/A",
        "action_items": actions,
    }

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--supplies-omr", type=float, required=True)
    p.add_argument("--vat-registered", choices=["true", "false"], default="true")
    p.add_argument("--b2c", choices=["true", "false"], default="false")
    p.add_argument("--ecommerce", choices=["true", "false"], default="false")
    args = p.parse_args()
    res = evaluate_compliance(
        args.supplies_omr,
        args.vat_registered == "true",
        args.b2c == "true",
        args.ecommerce == "true",
    )
    print(json.dumps(res, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
