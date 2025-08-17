
from .base_scraper import BaseScraper
import requests
from bs4 import BeautifulSoup

class LiveMintScraper(BaseScraper):
	def fetch(self):
		url = "https://www.livemint.com/market"
		response = requests.get(url)
		return response.text

	def parse(self, html):
		soup = BeautifulSoup(html, "html.parser")
		headlines = []
		for h in soup.find_all(['h2', 'h3']):
			text = h.get_text(strip=True)
			if text:
				headlines.append(text)
		return headlines
