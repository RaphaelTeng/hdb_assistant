"""Deterministic grant/budget logic. The LLM never computes numbers."""
import json
from pathlib import Path

RULES_PATH = Path(__file__).resolve().parent.parent / "data" / "grant_rules.json"

# (label, lower, upper). Upper bound is used for checks => conservative.
INCOME_BANDS = [
    ("Up to $3,000", 0, 3000),
    ("$3,001 - $5,000", 3001, 5000),
    ("$5,001 - $7,000", 5001, 7000),
    ("$7,001 - $9,000", 7001, 9000),
    ("$9,001 - $14,000", 9001, 14000),
    ("Above $14,000", 14001, 10**9),
]


def load_rules() -> dict:
    return json.loads(RULES_PATH.read_text())


def _ehg_family(income: int, r: dict) -> int:
    if income > r["ehg"]["family_ceiling"]:
        return 0
    for t in r["ehg"]["family_tiers_ILLUSTRATIVE"]:
        if income <= t["max_income"]:
            return t["amount"]
    return 0


def compute_grants(*, household: str, first_timer: bool, income_upper: int,
                   flat_size: str, proximity: str, r: dict | None = None) -> dict:
    """household: 'family' | 'single'. proximity: 'none' | 'within_4km' | 'living_with'.
    income_upper: upper bound of the monthly household income band."""
    r = r or load_rules()
    out = {"items": [], "total": 0, "notes": []}
    if not first_timer:
        out["notes"].append("Second-timers have different (generally fewer) grant options - check HDB.")
        return out

    cpf = r["cpf_housing_grant"]
    ceiling = cpf["income_ceiling"][household]
    if income_upper > ceiling:
        out["notes"].append(f"Income band is above the ${ceiling:,} ceiling for the CPF Housing Grant.")
        return out

    out["items"].append(("CPF Housing Grant (resale)", cpf[household][flat_size]))

    if household == "family":
        ehg = _ehg_family(income_upper, r)
    else:
        # singles: ceiling and tiers apply to half of household income, at half the amount
        ehg = 0
        if income_upper <= r["ehg"]["single_ceiling"] * 2:
            ehg = int(_ehg_family(income_upper // 2, r) * r["ehg"]["single_factor"])
    if ehg:
        out["items"].append(("Enhanced CPF Housing Grant (EHG)", ehg))

    if proximity in ("living_with", "within_4km"):
        out["items"].append(("Proximity Housing Grant (PHG)", r["phg"][household][proximity]))

    out["total"] = sum(a for _, a in out["items"])
    return out


def compute_budget(*, price: int, grants_total: int, cpf_available: int,
                   loan_type: str, r: dict | None = None) -> dict:
    r = r or load_rules()
    ltv = r["loans"][loan_type]["max_ltv"]
    loan = int(price * ltv)
    downpayment = price - loan
    cash_needed = max(0, downpayment - grants_total - cpf_available)
    return {"ltv": ltv, "loan": loan, "downpayment": downpayment,
            "grants": grants_total, "cpf": cpf_available, "cash_needed": cash_needed}
