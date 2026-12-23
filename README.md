# Automated Cryptocurrency Trading Information System v122

Secure, modular, paper-only automated crypto trading information and strategy system with emphasis on cyber and data security architecture and adaptive strategies per asset class.

**Version**: v122 (further enhanced multi-factor adaptive strategies with ATR, multi-timeframe confirmation, liquidity filters, regime detection; advanced anomaly detection with isolation forest stubs and multi-asset correlation; strengthened zero-trust with dynamic risk budgets and expanded circuit breakers). Research and educational use only. No live order execution by default. Builds on v121, prior versions, and AI agent harness patterns from zeekiankok92.

## Features

- Multi-asset class trading strategies (Spot, Futures/Perpetuals, DeFi/Yield, Mid-Alt, High-Vol, Stablecoin pairs) with multi-factor adaptive signals (RSI, MACD, Bollinger %B, ATR volatility, multi-horizon, volume-weighted, regime-aware, liquidity-adjusted, adaptive thresholds)
- Refined indicators and adaptive thresholds based on volatility, regime, liquidity, and cross-asset correlation
- Advanced risk management, position sizing (volatility targeting, Kelly proxy), multi-stat anomaly vetoes (price, volume, entropy, residual, correlation, isolation forest proxy), dynamic risk budgets
- Strengthened zero-trust cyber/data security: encrypted vault, HMAC-signed immutable audit logs, anomaly detection, least privilege, circuit breakers, rate limiting, secret redaction, expanded pre-trade gates, input sanitization
- Data security: AES-256-GCM at rest (Fernet), TLS in transit, input validation, no secrets in memory longer than needed
- Extensible strategy framework with mandatory pre-trade risk/security gates
- Paper trading / simulation mode by default; live mode requires explicit security review and multi-approval stubs
- Synthetic data for safe testing and CI; ready for public market data feeds

## Architecture Overview

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for full cyber and data security design, threat model, and asset-class considerations.

## Quick Start

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m main demo
```

**Warning**: Educational and research purposes only. Never use real API keys without proper security review and vault setup. Trading involves substantial risk of loss. This system does not place real orders.

## Security Principles

- Zero hard-coded secrets; environment + vault
- All sensitive data encrypted at rest and in transit
- Immutable signed audit logs
- Rate limiting, anomaly detection, circuit breakers
- Sandboxed strategy execution
- Principle of least privilege
- Secret redaction in logs
- Adaptive multi-factor risk gates and dynamic budgets

## Contributing

PRs welcome for security hardening and additional adaptive strategies.

## License

MIT
