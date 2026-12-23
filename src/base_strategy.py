"""
Base Strategy Framework (Enhanced v122)
All asset-class strategies inherit from this.
Includes mandatory multi-factor risk and security checks with dynamic budgets.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging
from security.anomaly import AnomalyDetector

logger = logging.getLogger(__name__)

class BaseStrategy(ABC):
    def __init__(self, config: Dict[str, Any], risk_manager: Any):
        self.config = config
        self.risk_manager = risk_manager
        self.name = self.__class__.__name__
        self.anomaly = AnomalyDetector()
        self.risk_budget = config.get('risk_budget', 0.02)  # dynamic 2% default

    @abstractmethod
    def generate_signal(self, market_data: Dict) -> Optional[Dict]:
        """Return order signal or None. Must be safe."""
        pass

    def pre_trade_check(self, signal: Dict, market_data: Dict) -> bool:
        """Mandatory security and risk gate with expanded anomaly checks."""
        if not self.risk_manager.check_position_size(signal, self.risk_budget):
            logger.warning(f"Risk check failed for {self.name}")
            return False
        if not self.risk_manager.check_drawdown():
            logger.warning("Max drawdown breached")
            return False
        # Multi-anomaly checks
        ohlcv = market_data.get('ohlcv', [])
        prices = [d['close'] for d in ohlcv[-30:]] if ohlcv else []
        volumes = [d.get('volume', 1.0) for d in ohlcv[-30:]] if ohlcv else []
        if prices and self.anomaly.detect_price_anomaly(prices)['anomaly']:
            logger.warning("Price anomaly detected")
            return False
        if volumes and self.anomaly.detect_volume_spike(volumes)['anomaly']:
            logger.warning("Volume spike anomaly detected")
            return False
        if prices and self.anomaly.detect_entropy_anomaly(prices)['anomaly']:
            logger.warning("Entropy anomaly detected")
            return False
        if prices and self.anomaly.detect_residual_anomaly(prices)['anomaly']:
            logger.warning("Residual anomaly detected")
            return False
        # Additional correlation if multi-asset data present
        if 'correlated_prices' in market_data and prices:
            if self.anomaly.detect_correlation_anomaly(prices, market_data['correlated_prices'])['anomaly']:
                logger.warning("Correlation anomaly detected")
                return False
        return True

    def execute(self, market_data: Dict) -> Optional[Dict]:
        signal = self.generate_signal(market_data)
        if signal and self.pre_trade_check(signal, market_data):
            logger.info(f"Signal approved: {signal}")
            return signal
        return None
