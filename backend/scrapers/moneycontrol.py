
from .base_scraper import BaseScraper
import requests
from bs4 import BeautifulSoup

class MoneyControlScraper(BaseScraper):
	def fetch(self):
		url = "https://www.moneycontrol.com/news/business/markets/"
		response = requests.get(url)
		return response.text

	def parse(self, html):
		soup = BeautifulSoup(html, "html.parser")
		headlines = []
		for h in soup.find_all('h2'):
			text = h.get_text(strip=True)
			if text:
				headlines.append(text)
		return headlines
