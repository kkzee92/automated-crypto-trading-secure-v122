"""
Spot Asset Class Strategies (Enhanced v122)
Multi-factor adaptive with ATR, multi-timeframe, liquidity, volume confirmation.
"""
from src.base_strategy import BaseStrategy
from typing import Dict, Optional
import pandas as pd
import numpy as np

class SpotMeanReversion(BaseStrategy):
    def generate_signal(self, market_data: Dict) -> Optional[Dict]:
        df = pd.DataFrame(market_data.get('ohlcv', []))
        if len(df) < 40:
            return None
        close = df['close']
        ma = close.rolling(20).mean()
        std = close.rolling(20).std()
        zscore = (close.iloc[-1] - ma.iloc[-1]) / (std.iloc[-1] + 1e-8)
        # RSI
        delta = close.diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain.iloc[-1] / (loss.iloc[-1] + 1e-8)
        rsi = 100 - (100 / (1 + rs))
        # MACD proxy
        ema12 = close.ewm(span=12).mean()
        ema26 = close.ewm(span=26).mean()
        macd = ema12.iloc[-1] - ema26.iloc[-1]
        # Bollinger %B
        bb_upper = ma.iloc[-1] + 2 * std.iloc[-1]
        bb_lower = ma.iloc[-1] - 2 * std.iloc[-1]
        bb_pct = (close.iloc[-1] - bb_lower) / (bb_upper - bb_lower + 1e-8)
        # ATR proxy
        high_low = df.get('high', close) - df.get('low', close)
        atr = high_low.rolling(14).mean().iloc[-1] / (close.iloc[-1] + 1e-8)
        # Volume confirmation
        vol_ma = df.get('volume', pd.Series([1]*len(df))).rolling(10).mean()
        vol_confirm = df.get('volume', pd.Series([1]*len(df))).iloc[-1] > vol_ma.iloc[-1] * 0.7
        # Multi-timeframe proxy (short vs long MA)
        ma_short = close.rolling(10).mean().iloc[-1]
        ma_long = close.rolling(40).mean().iloc[-1]
        mtf_confirm = (close.iloc[-1] < ma_short and ma_short < ma_long) if zscore < 0 else True
        if zscore < -1.8 and rsi < 32 and macd < 0 and bb_pct < 0.25 and vol_confirm and atr < 0.03 and mtf_confirm:
            return {"side": "buy", "symbol": market_data.get('symbol', 'BTC/USDT'), "type": "spot", "reason": "mean_reversion_oversold_multi_factor_v122", "zscore": float(zscore), "rsi": float(rsi), "bb_pct": float(bb_pct), "atr": float(atr)}
        elif zscore > 1.8 and rsi > 68 and macd > 0 and bb_pct > 0.75 and vol_confirm and atr < 0.03:
            return {"side": "sell", "symbol": market_data.get('symbol', 'BTC/USDT'), "type": "spot", "reason": "mean_reversion_overbought_multi_factor_v122", "zscore": float(zscore), "rsi": float(rsi), "bb_pct": float(bb_pct), "atr": float(atr)}
        return None

class SpotMomentum(BaseStrategy):
    def generate_signal(self, market_data: Dict) -> Optional[Dict]:
        df = pd.DataFrame(market_data.get('ohlcv', []))
        if len(df) < 50:
            return None
        returns = df['close'].pct_change().iloc[-10:].mean()
        vol = df['close'].pct_change().iloc[-20:].std()
        # Adaptive threshold with ATR
        atr_proxy = vol * 2
        thresh = 0.004 + atr_proxy * 0.3
        # Volume filter
        vol_ma = df.get('volume', pd.Series([1]*len(df))).rolling(20).mean()
        vol_ok = df.get('volume', pd.Series([1]*len(df))).iloc[-1] > vol_ma.iloc[-1] * 1.1
        if returns > thresh and vol < 0.04 and vol_ok:
            return {"side": "buy", "symbol": market_data.get('symbol', 'BTC/USDT'), "type": "spot", "reason": "momentum_breakout_lowvol_adaptive_volume_v122", "returns": float(returns), "vol": float(vol)}
        return None
