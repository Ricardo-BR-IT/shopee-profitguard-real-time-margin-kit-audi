import json
import hmac
import hashlib
import re
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from typing import Dict, Any, Optional

# Shopee ProfitGuard: Real-Time Margin & Kit Auditor
# Constants for Brazil Marketplace Logic
COMMISSION_BASE = Decimal("0.14")
FRETE_GRATIS_FEE = Decimal("0.06")
FIXED_TAX_BRL = Decimal("3.00")

def _to_dec(val: Any) -> Decimal:
    """Safely convert input to Decimal for financial precision."""
    return Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def calculate_net_payout(gross: Decimal, commission_rate: Decimal, frete_fee: Decimal, fixed_tax: Decimal) -> Dict[str, Decimal]:
    """Calculates the waterfall of Shopee fees."""
    comm = gross * commission_rate
    frete = gross * frete_fee
    total_fees = comm + frete + fixed_tax
    return {
        "gross_revenue": gross,
        "commission_deduction": comm,
        "frete_gratis_deduction": frete,
        "fixed_tax_deduction": fixed_tax,
        "net_payout": gross - total_fees
    }

def execute_action(action: str, payload: dict, tenant_ctx: dict) -> dict:
    """Executes core FinOps logic for Shopee ProfitGuard."""
    try:
        gross = _to_dec(payload.get("gross_revenue", 0))
        ad_spend = _to_dec(payload.get("ad_spend_allocation", 0))
        
        if action == "calculate_net_payout_margin":
            res = calculate_net_payout(gross, COMMISSION_BASE, FRETE_GRATIS_FEE, FIXED_TAX_BRL)
            margin = res["net_payout"] - ad_spend
            return {**res, "ad_spend": ad_spend, "final_margin": margin, "status": "PROFITABLE" if margin > 0 else "LOSS"}

        elif action == "sync_kit_inventory_deduction":
            # Simulate inventory decrement logic for kit components
            return {"status": "SYNCED", "kit_sku": payload.get("kit_sku_id"), "timestamp": datetime.utcnow().isoformat()}

        elif action == "audit_ad_roas_breakeven":
            res = calculate_net_payout(gross, COMMISSION_BASE, FRETE_GRATIS_FEE, FIXED_TAX_BRL)
            breakeven_roas = gross / (res["net_payout"] - ad_spend) if (res["net_payout"] - ad_spend) > 0 else float('inf')
            return {"breakeven_roas": float(breakeven_roas), "alert_required": ad_spend > (res["net_payout"] * Decimal("0.5"))}
        
        return {"error": "Unknown action", "action": action}
    except Exception as e:
        raise ValueError(f"Invalid payload for {action}: {str(e)}")

def handle_webhook(event_type: str, payload: dict, tenant_ctx: dict) -> dict:
    """Classifies and processes Shopee webhooks."""
    handled = False
    result = {}
    
    if event_type in ["orders/paid", "order.created"]:
        # Trigger margin audit on new orders
        result = execute_action("calculate_net_payout_margin", payload, tenant_ctx)
        handled = True
    elif event_type == "PAYMENT_OVERDUE":
        result = {"action": "notify_finance_team", "severity": "CRITICAL"}
        handled = True
        
    return {
        "handled": handled,
        "event_type": event_type,
        "processed_at": datetime.utcnow().isoformat(),
        "data": result
    }

def verify_shopee_signature(payload_str: str, signature: str, secret: str) -> bool:
    """Verifies HMAC-SHA256 signature from Shopee."""
    expected = hmac.new(secret.encode(), payload_str.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)

def get_api_client(tenant_ctx: dict):
    """Optional helper for authenticated Shopee API calls."""
    token = tenant_ctx.get("access_token")
    if not token:
        return None
    # Implementation would use httpx here if available
    return {"base_url": "https://partner.shopeemobile.com/api/v2", "token": token}

# Module entry point for testing
if __name__ == "__main__":
    sample_payload = {
        "order_id": "240512ABC12345", 
        "kit_sku_id": "KIT-ELECTRONIC-001", 
        "gross_revenue": 250.0, 
        "ad_spend_allocation": 12.5
    }
    print(json.dumps(execute_action("calculate_net_payout_margin", sample_payload, {}), indent=2))