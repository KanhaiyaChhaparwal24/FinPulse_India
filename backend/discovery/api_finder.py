
import requests
import json
from config.api_registry import API_REGISTRY_PATH

API_DIRECTORIES = [
	"https://rapidapi.com/search/finance",
	"https://programmableweb.com/category/financial/apis",
	"https://apilist.fun/category/finance",
	"https://public-apis.io/finance-apis"
]
FINANCIAL_PLATFORMS = [
	"https://polygon.io/docs",
	"https://finnhub.io/docs/api",
	"https://www.alphavantage.co/documentation",
	"https://iexcloud.io/docs/api"
]
INDIAN_SPECIFIC = [
	"https://www.nseindia.com/api-documentation",
	"https://www.bseindia.com/developers",
	"https://kite.trade/docs",
	"https://upstox.com/developer"
]
SEARCH_TERMS = [
	"indian stock market api",
	"nse bse api",
	"indian financial data api",
	"stock price api india"
]


from bs4 import BeautifulSoup
import time

def crawl_rapidapi():
	url = "https://rapidapi.com/search/finance"
	apis = []
	try:
		resp = requests.get(url, timeout=10)
		soup = BeautifulSoup(resp.text, "html.parser")
		for card in soup.select("div[data-testid='api-card']"):
			name = card.select_one("h3").text.strip() if card.select_one("h3") else None
			link = card.select_one("a")['href'] if card.select_one("a") else None
			if name and link:
				apis.append({
					"name": name,
					"url": f"https://rapidapi.com{link}",
					"discovery_method": "rapidapi",
					"initial_assessment": "requires_testing"
				})
	except Exception as e:
		print(f"[ERROR] RapidAPI crawl failed: {e}")
	return apis

def crawl_programmableweb():
	url = "https://www.programmableweb.com/category/financial/apis"
	apis = []
	try:
		resp = requests.get(url, timeout=10)
		soup = BeautifulSoup(resp.text, "html.parser")
		for row in soup.select("tr.views-row"):
			name = row.select_one("td.views-field-title a").text.strip() if row.select_one("td.views-field-title a") else None
			link = row.select_one("td.views-field-title a")['href'] if row.select_one("td.views-field-title a") else None
			if name and link:
				apis.append({
					"name": name,
					"url": f"https://www.programmableweb.com{link}",
					"discovery_method": "programmableweb",
					"initial_assessment": "requires_testing"
				})
	except Exception as e:
		print(f"[ERROR] ProgrammableWeb crawl failed: {e}")
	return apis

def crawl_all_directories():
	all_apis = []
	print("[INFO] Crawling RapidAPI...")
	all_apis.extend(crawl_rapidapi())
	time.sleep(1)
	print("[INFO] Crawling ProgrammableWeb...")
	all_apis.extend(crawl_programmableweb())
	# Add more crawlers for other sources as needed
	return all_apis

def discover_apis():
	"""
	Scalable API discovery from multiple sources.
	Returns a list of discovered API metadata.
	"""
	discovered = crawl_all_directories()
	# TODO: Implement endpoint extraction from API documentation for each discovered API
	# TODO: Implement quality assessment (latency, reliability, data coverage) for each API
	return discovered

def update_registry(new_apis):
	"""
	Update the discovered_apis.json registry file with new APIs.
	"""
	import os
	print(f"[DEBUG] update_registry called with {len(new_apis)} new APIs.")
	base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	registry_path = os.path.join(base_dir, API_REGISTRY_PATH)
	print(f"[DEBUG] Registry path: {registry_path}")
	try:
		with open(registry_path, 'r', encoding='utf-8') as f:
			registry = json.load(f)
		print(f"[DEBUG] Loaded registry with {len(registry)} entries.")
	except Exception as e:
		print(f"[DEBUG] Failed to load registry: {e}")
		registry = []
	registry.extend(new_apis)
	print(f"[DEBUG] Writing {len(registry)} entries to registry.")
	try:
		with open(registry_path, 'w', encoding='utf-8') as f:
			json.dump(registry, f, indent=2)
		print(f"[DEBUG] Registry updated successfully.")
	except Exception as e:
		print(f"[DEBUG] Failed to write registry: {e}")

if __name__ == "__main__":
	apis = discover_apis()
	update_registry(apis)
