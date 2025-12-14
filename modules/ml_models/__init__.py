"""
Machine Learning Models for TikiAnalysis
=========================================

This package contains machine learning models for analyzing Tiki book data:
- Price Optimization Model
- Market Segmentation 
- Demand Forecasting
- Sentiment Analysis
"""

from .price_optimizer import PriceOptimizer
from .market_segmentation import MarketSegmentation

__version__ = "1.0.0"
__all__ = ["PriceOptimizer", "MarketSegmentation"]
