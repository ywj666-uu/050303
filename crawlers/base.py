import time
import random
import requests
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

from config.settings import HEADERS, REQUEST_TIMEOUT, MAX_RETRIES, DELAY_BETWEEN_REQUESTS


class BaseCrawler(ABC):
    def __init__(self):
        self.headers = HEADERS.copy()
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.request_count = 0

    def make_request(
        self, 
        url: str, 
        method: str = "GET", 
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        json_data: Optional[Dict] = None
    ) -> Optional[requests.Response]:
        for attempt in range(MAX_RETRIES):
            try:
                time.sleep(DELAY_BETWEEN_REQUESTS * (1 + random.random()))
                
                if method.upper() == "GET":
                    response = self.session.get(
                        url, 
                        params=params,
                        timeout=REQUEST_TIMEOUT
                    )
                elif method.upper() == "POST":
                    response = self.session.post(
                        url,
                        params=params,
                        data=data,
                        json=json_data,
                        timeout=REQUEST_TIMEOUT
                    )
                else:
                    raise ValueError(f"Unsupported method: {method}")

                response.raise_for_status()
                self.request_count += 1
                return response

            except requests.exceptions.RequestException as e:
                print(f"Request failed (attempt {attempt + 1}/{MAX_RETRIES}): {e}")
                if attempt < MAX_RETRIES - 1:
                    wait_time = (attempt + 1) * 5
                    print(f"Waiting {wait_time} seconds before retry...")
                    time.sleep(wait_time)
                else:
                    print(f"Max retries reached for {url}")
                    return None

    def randomize_headers(self):
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0"
        ]
        self.headers["User-Agent"] = random.choice(user_agents)
        self.session.headers.update(self.headers)

    @abstractmethod
    def fetch_data(self, **kwargs) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def save_data(self, data: List[Dict[str, Any]], filepath: str):
        pass

    def close(self):
        self.session.close()
