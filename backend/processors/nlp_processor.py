# NLP processing functions for FinPulse India
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
from typing import Dict, List, Optional, Tuple
import asyncio
import logging
import re
import torch
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FinancialNLPProcessor:
    """Advanced NLP processor for financial text analysis using BERT transformers"""
    
    def __init__(self):
        self.sentiment_analyzer = None
        self.financial_sentiment_analyzer = None
        self._initialize_models()
        
    def _initialize_models(self):
        """Initialize BERT models for sentiment analysis"""
        try:
            # General sentiment analysis using BERT
            logger.info("Loading general sentiment analysis model...")
            self.sentiment_analyzer = pipeline(
                "sentiment-analysis",
                model="nlptown/bert-base-multilingual-uncased-sentiment",
                device=0 if torch.cuda.is_available() else -1
            )
            
            # Financial-specific sentiment analysis
            logger.info("Loading financial sentiment analysis model...")
            self.financial_sentiment_analyzer = pipeline(
                "sentiment-analysis",
                model="ProsusAI/finbert",
                device=0 if torch.cuda.is_available() else -1
            )
            
            logger.info("NLP models loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            # Fallback to basic sentiment analysis
            try:
                self.sentiment_analyzer = pipeline(
                    "sentiment-analysis",
                    model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                    device=-1  # Use CPU
                )
                logger.info("Fallback sentiment model loaded")
            except Exception as fallback_error:
                logger.error(f"Fallback model also failed: {fallback_error}")
                self.sentiment_analyzer = None
                self.financial_sentiment_analyzer = None
    
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text for sentiment analysis"""
        if not text:
            return ""
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        return text.strip()
    
    def extract_financial_entities(self, text: str) -> List[str]:
        """Extract financial entities like company names, stock symbols"""
        # Common Indian stock symbols pattern
        stock_pattern = r'\b[A-Z]{3,6}\b(?=\s|$|[.,!?])'
        companies = re.findall(stock_pattern, text.upper())
        
        # Common financial terms that indicate relevance
        financial_terms = [
            'stock', 'share', 'market', 'trading', 'investment', 'portfolio',
            'earnings', 'revenue', 'profit', 'loss', 'dividend', 'IPO',
            'NSE', 'BSE', 'NIFTY', 'SENSEX', 'rupee', 'crore', 'lakh'
        ]
        
        found_terms = []
        text_lower = text.lower()
        for term in financial_terms:
            if term in text_lower:
                found_terms.append(term)
        
        return list(set(companies + found_terms))
    
    async def analyze_sentiment(self, text: str, use_financial_model: bool = True) -> Dict:
        """Analyze sentiment of text using BERT transformers"""
        if not text or not self.sentiment_analyzer:
            return {
                'sentiment': 'neutral',
                'confidence': 0.0,
                'scores': {'positive': 0.33, 'neutral': 0.34, 'negative': 0.33},
                'financial_relevance': 0.0,
                'entities': []
            }
        
        cleaned_text = self.clean_text(text)
        if len(cleaned_text.strip()) < 10:  # Too short to analyze
            return {
                'sentiment': 'neutral',
                'confidence': 0.0,
                'scores': {'positive': 0.33, 'neutral': 0.34, 'negative': 0.33},
                'financial_relevance': 0.0,
                'entities': []
            }
        
        try:
            # Truncate text if too long (BERT has token limits)
            if len(cleaned_text) > 512:
                cleaned_text = cleaned_text[:500] + "..."
            
            # Use financial model if available and requested
            if use_financial_model and self.financial_sentiment_analyzer:
                result = self.financial_sentiment_analyzer(cleaned_text)
            else:
                result = self.sentiment_analyzer(cleaned_text)
            
            # Extract entities
            entities = self.extract_financial_entities(text)
            
            # Calculate financial relevance score
            financial_relevance = min(len(entities) * 0.2, 1.0)
            
            # Convert result to standardized format
            sentiment = result[0]['label'].lower()
            confidence = result[0]['score']
            
            # Map different model outputs to standard format
            if sentiment in ['positive', 'pos']:
                sentiment = 'positive'
            elif sentiment in ['negative', 'neg']:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            # Create score distribution
            scores = {'positive': 0.33, 'neutral': 0.34, 'negative': 0.33}
            if sentiment == 'positive':
                scores = {'positive': confidence, 'neutral': (1-confidence)/2, 'negative': (1-confidence)/2}
            elif sentiment == 'negative':
                scores = {'negative': confidence, 'neutral': (1-confidence)/2, 'positive': (1-confidence)/2}
            else:
                scores = {'neutral': confidence, 'positive': (1-confidence)/2, 'negative': (1-confidence)/2}
            
            return {
                'sentiment': sentiment,
                'confidence': confidence,
                'scores': scores,
                'financial_relevance': financial_relevance,
                'entities': entities,
                'model_used': 'finbert' if use_financial_model and self.financial_sentiment_analyzer else 'bert'
            }
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return {
                'sentiment': 'neutral',
                'confidence': 0.0,
                'scores': {'positive': 0.33, 'neutral': 0.34, 'negative': 0.33},
                'financial_relevance': 0.0,
                'entities': [],
                'error': str(e)
            }
    
    async def analyze_batch_sentiment(self, texts: List[str], use_financial_model: bool = True) -> List[Dict]:
        """Analyze sentiment for multiple texts efficiently"""
        if not texts:
            return []
        
        # Process in batches to avoid memory issues
        batch_size = 10
        results = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            batch_results = await asyncio.gather(*[
                self.analyze_sentiment(text, use_financial_model) 
                for text in batch
            ])
            results.extend(batch_results)
        
        return results
    
    def calculate_overall_sentiment(self, sentiment_results: List[Dict]) -> Dict:
        """Calculate overall sentiment from multiple analyses"""
        if not sentiment_results:
            return {
                'overall_sentiment': 'neutral',
                'confidence': 0.0,
                'sentiment_distribution': {'positive': 0.33, 'neutral': 0.34, 'negative': 0.33},
                'total_analyzed': 0,
                'financial_relevance': 0.0
            }
        
        # Filter out results with errors
        valid_results = [r for r in sentiment_results if 'error' not in r]
        
        if not valid_results:
            return {
                'overall_sentiment': 'neutral',
                'confidence': 0.0,
                'sentiment_distribution': {'positive': 0.33, 'neutral': 0.34, 'negative': 0.33},
                'total_analyzed': 0,
                'financial_relevance': 0.0
            }
        
        # Calculate weighted averages
        total_confidence = sum(r['confidence'] for r in valid_results)
        sentiment_counts = {'positive': 0, 'neutral': 0, 'negative': 0}
        weighted_scores = {'positive': 0, 'neutral': 0, 'negative': 0}
        total_financial_relevance = sum(r['financial_relevance'] for r in valid_results)
        
        for result in valid_results:
            sentiment = result['sentiment']
            confidence = result['confidence']
            
            sentiment_counts[sentiment] += 1
            
            # Weight by confidence and financial relevance
            weight = confidence * (1 + result['financial_relevance'])
            for key in weighted_scores:
                weighted_scores[key] += result['scores'][key] * weight
        
        # Normalize weighted scores
        total_weight = sum(weighted_scores.values())
        if total_weight > 0:
            for key in weighted_scores:
                weighted_scores[key] /= total_weight
        
        # Determine overall sentiment
        overall_sentiment = max(weighted_scores, key=weighted_scores.get)
        overall_confidence = weighted_scores[overall_sentiment]
        avg_financial_relevance = total_financial_relevance / len(valid_results)
        
        return {
            'overall_sentiment': overall_sentiment,
            'confidence': overall_confidence,
            'sentiment_distribution': weighted_scores,
            'total_analyzed': len(valid_results),
            'financial_relevance': avg_financial_relevance,
            'raw_counts': sentiment_counts
        }
    
    async def analyze_news_sentiment(self, news_articles: List[Dict]) -> Dict:
        """Analyze sentiment for a list of news articles"""
        if not news_articles:
            return {
                'overall_sentiment': 'neutral',
                'confidence': 0.0,
                'sentiment_scores': {'positive': 0.33, 'neutral': 0.34, 'negative': 0.33},
                'analyzed_count': 0,
                'articles_sentiment': []
            }
        
        # Extract text from articles
        texts = []
        for article in news_articles:
            title = article.get('title', '')
            description = article.get('description', '')
            # Combine title and description, giving more weight to title
            combined_text = f"{title}. {description}"
            texts.append(combined_text)
        
        # Analyze sentiment for all texts
        sentiment_results = await self.analyze_batch_sentiment(texts, use_financial_model=True)
        
        # Calculate overall sentiment
        overall_stats = self.calculate_overall_sentiment(sentiment_results)
        
        # Add sentiment to individual articles
        articles_with_sentiment = []
        for i, article in enumerate(news_articles):
            article_copy = article.copy()
            if i < len(sentiment_results):
                article_copy['sentiment_analysis'] = sentiment_results[i]
            articles_with_sentiment.append(article_copy)
        
        return {
            'overall_sentiment': overall_stats['overall_sentiment'],
            'confidence': overall_stats['confidence'],
            'sentiment_scores': overall_stats['sentiment_distribution'],
            'analyzed_count': overall_stats['total_analyzed'],
            'financial_relevance': overall_stats['financial_relevance'],
            'articles_sentiment': articles_with_sentiment,
            'raw_sentiment_counts': overall_stats.get('raw_counts', {})
        }

# Global instance
nlp_processor = FinancialNLPProcessor()
