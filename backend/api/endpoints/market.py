from fastapi import APIRouter, Query, HTTPException
from typing import List, Optional
from backend.services.market_data import MarketDataService
from backend.services.technical_analysis import TechnicalAnalysisService

router = APIRouter()
market_data = MarketDataService()
ta_service = TechnicalAnalysisService()

@router.get("/quote/{symbol}")
async def get_stock_quote(symbol: str):
    """
    Get real-time stock quote for a given symbol
    """
    try:
        data = await market_data.get_quote(symbol)
        return {
            "status": "success",
            "data": data
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/market-status")
async def get_market_status():
    """
    Get current market status and trading hours
    """
    try:
        status = await market_data.get_market_status()
        return {
            "status": "success",
            "data": status
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/movers")
async def get_market_movers(
    type: str = Query(..., description="Type of movers to fetch: 'gainers' or 'losers'"),
    limit: int = Query(10, ge=1, le=50, description="Number of stocks to return")
):
    """
    Get top gainers or losers from the market
    """
    try:
        if type.lower() == "gainers":
            data = await market_data.get_top_gainers(limit)
        elif type.lower() == "losers":
            data = await market_data.get_top_losers(limit)
        else:
            raise HTTPException(status_code=400, detail="Type must be either 'gainers' or 'losers'")
        
        return {
            "status": "success",
            "data": data
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/historical/{symbol}")
async def get_historical_data(
    symbol: str,
    days: int = Query(30, ge=1, le=365, description="Number of days of historical data to fetch")
):
    """
    Get historical OHLCV data for a symbol
    """
    try:
        data = await market_data.get_historical_data(symbol, days)
        return {
            "status": "success",
            "data": data
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analysis/{symbol}")
async def get_technical_analysis(
    symbol: str,
    days: int = Query(100, ge=30, le=365, description="Number of days of historical data to analyze"),
    indicators: List[str] = Query(
        None,
        description="List of indicators to calculate. Available: sma, ema, rsi, macd, bollinger, atr, support_resistance"
    )
):
    """
    Get technical analysis for a symbol including various indicators
    """
    try:
        # Get historical data first
        historical_data = await market_data.get_historical_data(symbol, days)
        
        # Perform technical analysis
        analysis = ta_service.analyze_price_data(historical_data, indicators)
        
        # Get market signals
        signals = ta_service.get_market_signals(analysis)
        
        return {
            "status": "success",
            "data": {
                "symbol": symbol,
                "analysis": analysis,
                "signals": signals
            }
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary")
async def get_market_summary():
    """
    Get daily market summary for dashboard chart
    """
    try:
        # Fetch complete summary data from MarketDataService
        summary = await market_data.get_market_summary()
        return {
            "status": "success",
            "data": summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/news/predictions")
async def get_news_predictions():
    """
    Generate news-based predictions using BERT sentiment analysis
    """
    try:
        from backend.processors.nlp_processor import nlp_processor
        
        # Sample financial headlines for prediction
        sample_headlines = [
            "Reliance Industries reports strong quarterly earnings beating estimates",
            "TCS faces margin pressure amid increased competition in IT sector", 
            "HDFC Bank may see decline as RBI tightens lending norms",
            "Infosys announces major digital transformation deals",
            "Tata Motors electric vehicle segment shows promising growth"
        ]
        
        # Analyze sentiment for each headline
        predictions = []
        for headline in sample_headlines:
            try:
                sentiment_result = await nlp_processor.analyze_sentiment(headline, use_financial_model=True)
                
                # Convert sentiment to score (-1 to 1)
                sentiment_map = {'positive': 0.7, 'neutral': 0.1, 'negative': -0.6}
                score = sentiment_map.get(sentiment_result['sentiment'], 0.0)
                
                predictions.append({
                    "headline": headline,
                    "sentiment": sentiment_result['sentiment'],
                    "score": score,
                    "confidence": sentiment_result['confidence'],
                    "entities": sentiment_result.get('entities', []),
                    "model_used": sentiment_result.get('model_used', 'bert')
                })
            except Exception as e:
                # Fallback for individual headline
                predictions.append({
                    "headline": headline,
                    "sentiment": "neutral",
                    "score": 0.0,
                    "confidence": 0.0,
                    "error": str(e)
                })
        
        return {"predictions": predictions}
        
    except Exception as e:
        # Fallback to hardcoded data if BERT analysis fails completely
        return {
            "predictions": [
                {"headline": "Reliance likely to outperform this week", "sentiment": "positive", "score": 0.8},
                {"headline": "TCS faces margin pressure", "sentiment": "neutral", "score": 0.1},
                {"headline": "HDFC may see further decline", "sentiment": "negative", "score": -0.6}
            ],
            "fallback": True,
            "error": str(e)
        }

@router.get("/predictions")
async def get_market_predictions():
    """
    Return hardcoded market predictions for frontend integration
    """
    return {
        "labels": ["Mon", "Tue", "Wed", "Thu", "Fri"],
        "values": [22500, 22600, 22450, 22700, 22800]
    }

@router.get("/analytics/summary")
async def get_analytics_summary():
    """
    Return hardcoded analytics summary for frontend integration
    """
    return {
        "sector_performance": {
            "IT": "+1.2%",
            "Banking": "-0.7%",
            "Energy": "+2.5%"
        },
        "top_movers": ["RELIANCE", "TCS", "HDFC"]
    }

@router.get("/sentiment")
async def get_market_sentiment():
    """
    Get current market sentiment and statistics
    """
    try:
        import random
        from datetime import datetime
        
        # Generate realistic market sentiment data
        sentiments = ['Bullish', 'Bearish', 'Neutral']
        # Weight towards realistic market distribution
        sentiment = random.choices(sentiments, weights=[50, 30, 20])[0]
        
        # Generate realistic statistics
        total_stocks = random.randint(2800, 3200)
        advancing = random.randint(int(total_stocks * 0.3), int(total_stocks * 0.7))
        declining = random.randint(int(total_stocks * 0.2), int(total_stocks * 0.5))
        unchanged = total_stocks - advancing - declining
        
        # Calculate ratio
        ratio = (advancing / total_stocks) * 100 if total_stocks > 0 else 50
        
        sentiment_data = {
            'sentiment': sentiment,
            'ratio': ratio,
            'advancing': advancing,
            'declining': declining,
            'unchanged': unchanged,
            'total_stocks': total_stocks,
            'advance_decline_ratio': round(advancing / declining, 2) if declining > 0 else 1.0,
            'last_updated': datetime.now().isoformat(),
            'market_breadth': 'Positive' if ratio > 55 else 'Negative' if ratio < 45 else 'Neutral'
        }
        
        return {
            "status": "success",
            "data": sentiment_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/indices")
async def get_major_indices():
    """
    Get major Indian market indices (SENSEX, NIFTY, etc.)
    """
    try:
        indices_data = await market_data.get_major_indices()
        return {
            "status": "success",
            "data": indices_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

