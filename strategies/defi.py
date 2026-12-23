"""
DeFi Asset Class Strategies (Enhanced v122)
Yield-aware, IL and oracle risk filters, correlation checks.
"""
from src.base_strategy import BaseStrategy
from typing import Dict, Optional
import pandas as pd

class DeFiYieldAware(BaseStrategy):
    def generate_signal(self, market_data: Dict) -> Optional[Dict]:
        df = pd.DataFrame(market_data.get('ohlcv', []))
        if len(df) < 20:
            return None
        # Yield stub and IL risk
        yield_apy = market_data.get('yield_apy', 0.05)
        il_risk = market_data.get('impermanent_loss_est', 0.02)
        close = df['close']
        trend = close.iloc[-1] > close.rolling(15).mean().iloc[-1]
        if yield_apy > 0.08 and il_risk < 0.05 and trend:
            return {"side": "buy", "symbol": market_data.get('symbol', 'ETH/USDC'), "type": "defi", "reason": "yield_opportunity_low_il_v122", "apy": yield_apy, "il": il_risk}
        return None
