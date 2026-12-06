import pytest
from decimal import Decimal
from handler import execute_action, handle_webhook

@pytest.fixture
def base_payload():
    return {
        "order_id": "240512ABC12345",
        "kit_sku_id": "KIT-ELECTRONIC-001",
        "gross_revenue": 250.0,
        "ad_spend_allocation": 12.5
    }

def test_sync_kit_inventory_deduction(base_payload):
    """Test inventory sync logic with standard payload."""
    result = execute_action("sync_kit_inventory_deduction", base_payload, {})
    assert result["status"] == "SYNCED"
    assert result["kit_sku"] == "KIT-ELECTRONIC-001"
    assert "timestamp" in result

def test_calculate_net_payout_margin_logic(base_payload):
    """Test financial waterfall calculation and margin status."""
    result = execute_action("calculate_net_payout_margin", base_payload, {})
    
    # 250 * 0.14 = 35.00
    # 250 * 0.06 = 15.00
    # Fixed = 3.00
    # Total Fees = 53.00
    # Net Payout = 250 - 53 = 197.00
    # Margin = 197 - 12.5 = 184.50
    assert result["commission_deduction"] == Decimal("35.00")
    assert result["net_payout"] == Decimal("197.00")
    assert result["final_margin"] == Decimal("184.50")
    assert result["status"] == "PROFITABLE"

def test_audit_ad_roas_breakeven_edge_cases():
    """Test ROAS calculation with high ad spend (Loss scenario)."""
    payload = {"gross_revenue": 100.0, "ad_spend_allocation": 80.0}
    # Fees: 14 + 6 + 3 = 23. Net: 77. Margin: 77 - 80 = -3.
    result = execute_action("audit_ad_roas_breakeven", payload, {})
    assert result["alert_required"] is True
    assert isinstance(result["breakeven_roas"], float)

def test_handle_webhook_integration():
    """Verify webhook classification and processing."""
    payload = {"gross_revenue": 100.0}
    response = handle_webhook("orders/paid", payload, {})
    
    assert response["handled"] is True
    assert response["event_type"] == "orders/paid"
    assert "data" in response
    assert response["data"]["status"] == "PROFITABLE"

def test_boundary_zero_values():
    """Test resilience against zero revenue and negative inputs."""
    payload = {"gross_revenue": 0, "ad_spend_allocation": 0}
    result = execute_action("calculate_net_payout_margin", payload, {})
    
    # Fees: 0 + 0 + 3 = 3. Net: -3. Margin: -3.
    assert result["net_payout"] == Decimal("-3.00")
    assert result["status"] == "LOSS"

def test_invalid_action_handling():
    """Verify error handling for unknown actions."""
    result = execute_action("unknown_action", {}, {})
    assert "error" in result
    assert result["action"] == "unknown_action"

def test_malformed_payload_raises_error():
    """Verify that non-numeric inputs trigger ValueError."""
    with pytest.raises(ValueError, match="Invalid payload"):
        execute_action("calculate_net_payout_margin", {"gross_revenue": "invalid"}, {})

def test_webhook_unhandled_event():
    """Verify that unknown webhook events return handled=False."""
    response = handle_webhook("unknown_event", {}, {})
    assert response["handled"] is False
    assert response["data"] == {}