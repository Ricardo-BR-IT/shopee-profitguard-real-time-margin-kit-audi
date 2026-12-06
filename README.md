# Shopee ProfitGuard: Real-Time Margin & Kit Auditor (SHOPEE)

Automates the reconciliation of Shopee's 20%+ commission structure against real-time ad ROAS to prevent 'ghost sales' where kit-based inventory costs exceed net payouts. It triggers instant alerts when the margin-per-order drops below the breakeven threshold defined by your specific tax nexus.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/shopee/shopee-profitguard-real-time-margin-kit-audi
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/shopee/shopee-profitguard-real-time-margin-kit-audi/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/shopee/shopee-profitguard-real-time-margin-kit-audi`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/shopee-profitguard-real-time-margin-kit-audi/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
