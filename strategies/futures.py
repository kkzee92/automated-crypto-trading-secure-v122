"""
Futures/Perpetuals Asset Class Strategies (Enhanced v122)
Adaptive with funding rate awareness stubs, reduced sizing, residual filters.
"""
from src.base_strategy import BaseStrategy
from typing import Dict, Optional
import pandas as pd
import numpy as np

class FuturesAdaptive(BaseStrategy):
    def generate_signal(self, market_data: Dict) -> Optional[Dict]:
        df = pd.DataFrame(market_data.get('ohlcv', []))
        if len(df) < 30:
            return None
        close = df['close']
        returns = close.pct_change().iloc[-5:].mean()
        vol = close.pct_change().std()
        # Funding rate stub (positive = longs pay shorts)
        funding = market_data.get('funding_rate', 0.0001)
        # Reduced sensitivity for leverage
        if returns > 0.002 and vol < 0.03 and funding < 0.0005:
            return {"side": "buy", "symbol": market_data.get('symbol', 'BTC/USDT'), "type": "futures", "reason": "futures_momentum_low_funding_v122", "returns": float(returns), "funding": funding}
        elif returns < -0.002 and vol < 0.03 and funding > -0.0005:
            return {"side": "sell", "symbol": market_data.get('symbol', 'BTC/USDT'), "type": "futures", "reason": "futures_momentum_short_v122", "returns": float(returns)}
        return None
