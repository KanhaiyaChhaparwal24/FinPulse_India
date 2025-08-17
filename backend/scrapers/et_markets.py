
from .base_scraper import BaseScraper
import requests
from bs4 import BeautifulSoup

class ETMarketsScraper(BaseScraper):
	def fetch(self):
		url = "https://economictimes.indiatimes.com/markets"
		response = requests.get(url)
		return response.text

	def parse(self, html):
		soup = BeautifulSoup(html, "html.parser")
		headlines = []
		for h in soup.find_all('h3'):
			text = h.get_text(strip=True)
			if text:
				headlines.append(text)
		return headlines
