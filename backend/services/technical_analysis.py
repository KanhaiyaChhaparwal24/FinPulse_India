import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime

class TechnicalAnalysis:
    @staticmethod
    def calculate_sma(data: List[float], period: int) -> List[float]:
        """Calculate Simple Moving Average"""
        return pd.Series(data).rolling(window=period).mean().tolist()

    @staticmethod
    def calculate_ema(data: List[float], period: int) -> List[float]:
        """Calculate Exponential Moving Average"""
        return pd.Series(data).ewm(span=period, adjust=False).mean().tolist()

    @staticmethod
    def calculate_rsi(data: List[float], period: int = 14) -> List[float]:
        """Calculate Relative Strength Index"""
        df = pd.Series(data)
        delta = df.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.tolist()

    @staticmethod
    def calculate_macd(data: List[float], fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> Dict[str, List[float]]:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        df = pd.Series(data)
        exp1 = df.ewm(span=fast_period, adjust=False).mean()
        exp2 = df.ewm(span=slow_period, adjust=False).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=signal_period, adjust=False).mean()
        histogram = macd - signal
        
        return {
            "macd": macd.tolist(),
            "signal": signal.tolist(),
            "histogram": histogram.tolist()
        }

    @staticmethod
    def calculate_bollinger_bands(data: List[float], period: int = 20, num_std: float = 2) -> Dict[str, List[float]]:
        """Calculate Bollinger Bands"""
        df = pd.Series(data)
        sma = df.rolling(window=period).mean()
        std = df.rolling(window=period).std()
        
        upper_band = sma + (std * num_std)
        lower_band = sma - (std * num_std)
        
        return {
            "middle": sma.tolist(),
            "upper": upper_band.tolist(),
            "lower": lower_band.tolist()
        }

    @staticmethod
    def calculate_atr(high: List[float], low: List[float], close: List[float], period: int = 14) -> List[float]:
        """Calculate Average True Range"""
        high = pd.Series(high)
        low = pd.Series(low)
        close = pd.Series(close)
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        return atr.tolist()

    @staticmethod
    def calculate_support_resistance(high: List[float], low: List[float], period: int = 14) -> Dict[str, List[float]]:
        """Calculate Support and Resistance levels using pivot points"""
        highs = pd.Series(high)
        lows = pd.Series(low)
        
        # Find local maxima and minima
        resistance = highs.rolling(window=period, center=True).max()
        support = lows.rolling(window=period, center=True).min()
        
        return {
            "support": support.tolist(),
            "resistance": resistance.tolist()
        }

class TechnicalAnalysisService:
    def __init__(self):
        self.ta = TechnicalAnalysis()

    def analyze_price_data(self, 
                         ohlcv_data: List[Dict],
                         indicators: Optional[List[str]] = None) -> Dict:
        """
        Analyze price data with selected technical indicators
        """
        # Convert data to lists
        df = pd.DataFrame(ohlcv_data)
        close_prices = df['close'].astype(float).tolist()
        high_prices = df['high'].astype(float).tolist()
        low_prices = df['low'].astype(float).tolist()
        
        # Default indicators if none specified
        if indicators is None:
            indicators = ['sma', 'ema', 'rsi', 'macd', 'bollinger', 'atr', 'support_resistance']
        
        result = {
            "timestamp": df['timestamp'].tolist(),
            "close": close_prices
        }
        
        # Calculate requested indicators
        for indicator in indicators:
            if indicator == 'sma':
                result['sma_20'] = self.ta.calculate_sma(close_prices, 20)
                result['sma_50'] = self.ta.calculate_sma(close_prices, 50)
                result['sma_200'] = self.ta.calculate_sma(close_prices, 200)
            
            elif indicator == 'ema':
                result['ema_12'] = self.ta.calculate_ema(close_prices, 12)
                result['ema_26'] = self.ta.calculate_ema(close_prices, 26)
            
            elif indicator == 'rsi':
                result['rsi'] = self.ta.calculate_rsi(close_prices)
            
            elif indicator == 'macd':
                result['macd'] = self.ta.calculate_macd(close_prices)
            
            elif indicator == 'bollinger':
                result['bollinger'] = self.ta.calculate_bollinger_bands(close_prices)
            
            elif indicator == 'atr':
                result['atr'] = self.ta.calculate_atr(high_prices, low_prices, close_prices)
            
            elif indicator == 'support_resistance':
                result['support_resistance'] = self.ta.calculate_support_resistance(high_prices, low_prices)
        
        return result

    def get_market_signals(self, analysis_result: Dict) -> Dict[str, str]:
        """
        Generate trading signals based on technical analysis
        """
        signals = {}
        
        # RSI signals
        if 'rsi' in analysis_result:
            rsi = analysis_result['rsi'][-1]  # Get latest RSI value
            if rsi > 70:
                signals['rsi'] = 'Overbought'
            elif rsi < 30:
                signals['rsi'] = 'Oversold'
            else:
                signals['rsi'] = 'Neutral'
        
        # MACD signals
        if 'macd' in analysis_result:
            macd = analysis_result['macd']
            if macd['histogram'][-1] > 0 and macd['histogram'][-2] <= 0:
                signals['macd'] = 'Bullish Crossover'
            elif macd['histogram'][-1] < 0 and macd['histogram'][-2] >= 0:
                signals['macd'] = 'Bearish Crossover'
            else:
                signals['macd'] = 'No Crossover'
        
        # Bollinger Bands signals
        if 'bollinger' in analysis_result:
            bb = analysis_result['bollinger']
            close = analysis_result['close'][-1]
            if close > bb['upper'][-1]:
                signals['bollinger'] = 'Overbought'
            elif close < bb['lower'][-1]:
                signals['bollinger'] = 'Oversold'
            else:
                signals['bollinger'] = 'Within Bands'
        
        # Moving Average signals
        if 'sma_50' in analysis_result and 'sma_200' in analysis_result:
            sma_50 = analysis_result['sma_50'][-1]
            sma_200 = analysis_result['sma_200'][-1]
            if sma_50 > sma_200:
                signals['moving_averages'] = 'Golden Cross (Bullish)'
            elif sma_50 < sma_200:
                signals['moving_averages'] = 'Death Cross (Bearish)'
            else:
                signals['moving_averages'] = 'Neutral'
        
        return signals
