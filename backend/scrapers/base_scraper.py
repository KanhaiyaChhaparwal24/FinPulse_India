
from abc import ABC, abstractmethod

class BaseScraper(ABC):
	"""
	Abstract base class for all news scrapers.
	"""
	@abstractmethod
	def fetch(self):
		pass

	@abstractmethod
	def parse(self, html):
		pass
