"""
Main entrypoint for the automated crypto trading information system v122.
Supports paper mode by default. Enhanced demo with multi-factor and multi-asset.
"""
import argparse
import logging
from strategies.spot import SpotMeanReversion, SpotMomentum
from strategies.futures import FuturesAdaptive
from strategies.defi import DeFiYieldAware
from security.vault import AuditLogger, SecureVault

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="paper", choices=["paper", "live"])
    parser.add_argument("--strategy", default="spot_mean_reversion")
    args = parser.parse_args()

    if args.mode == "live":
        logger.warning("Live mode requires full security review, multi-approval, and real keys via vault. Aborting for safety.")
        return

    audit = AuditLogger()
    vault = SecureVault()
    audit.log_event("system_start", {"mode": args.mode, "strategy": args.strategy, "version": "v122"})

    # Demo market data with volume and synthetic correlation
    demo_data = {
        "symbol": "BTC/USDT",
        "ohlcv": [{"close": 60000 + i*8 + (i%5)*2, "volume": 100 + i*4} for i in range(50)],
        "correlated_prices": [60000 + i*7 for i in range(50)]
    }

    class DummyRM:
        def check_position_size(self, s, budget=0.02): return True
        def check_drawdown(self): return True

    strategies = {
        "spot_mean_reversion": SpotMeanReversion,
        "spot_momentum": SpotMomentum,
        "futures_adaptive": FuturesAdaptive,
        "defi_yield": DeFiYieldAware
    }

    StratClass = strategies.get(args.strategy, SpotMeanReversion)
    strat = StratClass({}, risk_manager=DummyRM())
    signal = strat.execute(demo_data)
    if signal:
        logger.info(f"Paper signal: {signal}")
        audit.log_event("paper_signal", signal)
    else:
        logger.info("No signal generated (risk gates or conditions not met)")

    logger.info("System cycle complete (paper mode v122)")

if __name__ == "__main__":
    main()
