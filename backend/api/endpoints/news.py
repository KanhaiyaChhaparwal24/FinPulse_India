from fastapi import APIRouter
from backend.scrapers.et_markets import ETMarketsScraper
from backend.scrapers.moneycontrol import MoneyControlScraper
from backend.scrapers.livemint import LiveMintScraper
import asyncio
from typing import Dict, List, Any

router = APIRouter()

@router.get('/latest')
async def get_latest_news():
    try:
        et_scraper = ETMarketsScraper()
        mc_scraper = MoneyControlScraper()
        lm_scraper = LiveMintScraper()
        
        # Run scrapers with timeouts
        et_news = await asyncio.wait_for(asyncio.to_thread(et_scraper.fetch), timeout=10.0)
        mc_news = await asyncio.wait_for(asyncio.to_thread(mc_scraper.fetch), timeout=10.0)
        lm_news = await asyncio.wait_for(asyncio.to_thread(lm_scraper.fetch), timeout=10.0)
        
        return {
            "status": "success",
            "data": {
                "et_markets": et_scraper.parse(et_news) if et_news else [],
                "moneycontrol": mc_scraper.parse(mc_news) if mc_news else [],
                "livemint": lm_scraper.parse(lm_news) if lm_news else []
            }
        }
    except asyncio.TimeoutError:
        return {
            "status": "error",
            "message": "Request timed out while fetching news",
            "data": {"et_markets": [], "moneycontrol": [], "livemint": []}
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error fetching news: {str(e)}",
            "data": {"et_markets": [], "moneycontrol": [], "livemint": []}
        }

@router.get('/sentiment')
async def get_news_sentiment():
    try:
        # Import here to avoid circular imports
        from backend.processors.nlp_processor import nlp_processor
        
        # First get the latest news
        latest_news = await get_latest_news()
        if latest_news.get("status") == "error":
            return latest_news
        
        news_data = latest_news["data"]
        all_news = []
        for source in news_data.values():
            all_news.extend(source)
        
        # Use BERT-based sentiment analysis
        sentiment_analysis = await nlp_processor.analyze_news_sentiment(all_news)
        
        return {
            "status": "success",
            "data": {
                "overall_sentiment": sentiment_analysis["overall_sentiment"],
                "sentiment_scores": sentiment_analysis["sentiment_scores"],
                "analyzed_count": sentiment_analysis["analyzed_count"],
                "financial_relevance": sentiment_analysis.get("financial_relevance", 0.0),
                "confidence": sentiment_analysis.get("confidence", 0.0),
                "model_info": "BERT-based financial sentiment analysis",
                "detailed_breakdown": sentiment_analysis.get("raw_sentiment_counts", {})
            }
        }
    except Exception as e:
        # Fallback to mock data if BERT analysis fails
        return {
            "status": "success", 
            "data": {
                "overall_sentiment": "neutral",
                "sentiment_scores": {
                    "positive": 0.35,
                    "neutral": 0.45,
                    "negative": 0.20
                },
                "analyzed_count": 0,
                "error": f"BERT analysis failed, using fallback: {str(e)}",
                "model_info": "Fallback mock data"
            }
        }

@router.get('/by-company/{symbol}')
async def get_company_news(symbol: str):
    try:
        # Import here to avoid circular imports
        from backend.processors.nlp_processor import nlp_processor
        
        # First get the latest news
        latest_news = await get_latest_news()
        if latest_news.get("status") == "error":
            return latest_news
        
        news_data = latest_news["data"]
        company_news = []
        
        # Collect news mentioning the company symbol
        symbol = symbol.upper()
        for source, articles in news_data.items():
            filtered_news = [
                article for article in articles 
                if symbol in article.get("title", "").upper() 
                or symbol in article.get("description", "").upper()
            ]
            for article in filtered_news:
                article["source"] = source
                company_news.append(article)
        
        # Analyze sentiment for company-specific news
        company_sentiment = None
        if company_news:
            try:
                company_sentiment = await nlp_processor.analyze_news_sentiment(company_news)
            except Exception as sentiment_error:
                # Log error but don't fail the entire request
                print(f"Sentiment analysis failed for {symbol}: {sentiment_error}")
        
        return {
            "status": "success",
            "data": {
                "symbol": symbol,
                "news_count": len(company_news),
                "articles": company_news,
                "sentiment_analysis": company_sentiment if company_sentiment else {
                    "overall_sentiment": "neutral",
                    "confidence": 0.0,
                    "sentiment_scores": {"positive": 0.33, "neutral": 0.34, "negative": 0.33}
                }
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error fetching company news: {str(e)}",
            "data": None
        }

@router.get('/summaries')
async def get_news_summaries():
    try:
        # First get the latest news
        latest_news = await get_latest_news()
        if latest_news.get("status") == "error":
            return latest_news
        
        news_data = latest_news["data"]
        summaries = {}
        
        # TODO: Implement proper text summarization using an NLP model
        # For now, return truncated descriptions
        for source, articles in news_data.items():
            summaries[source] = [
                {
                    "title": article.get("title"),
                    "summary": article.get("description", "")[:200] + "..." if article.get("description") else None,
                    "url": article.get("url")
                }
                for article in articles[:5]  # Only summarize top 5 articles per source
            ]
        
        return {
            "status": "success",
            "data": {
                "summaries": summaries,
                "total_summarized": sum(len(s) for s in summaries.values())
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error generating summaries: {str(e)}",
            "data": None
        }

@router.get("/predictions")
async def get_news_predictions():
    """
    Return hardcoded news predictions for frontend integration
    """
    return {
        "predictions": [
            {"headline": "Reliance likely to outperform this week", "sentiment": "positive", "score": 0.8},
            {"headline": "TCS faces margin pressure", "sentiment": "neutral", "score": 0.1},
            {"headline": "HDFC may see further decline", "sentiment": "negative", "score": -0.6}
        ]
    }
