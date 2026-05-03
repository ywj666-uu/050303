import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
from pathlib import Path

from crawlers.base import BaseCrawler
from config.settings import (
    CITIES_SOUTH, CITIES_NORTH, FOOD_CATEGORIES, DATA_DIR
)


class SocialMediaCrawler(BaseCrawler):
    PLATFORMS = ["微博", "知乎", "小红书", "抖音"]
    
    KEYWORDS_SWEET = ["甜粽子", "甜豆花", "汤圆", "糖水", "糖醋", "拔丝"]
    KEYWORDS_SALTY = ["咸粽子", "咸豆花", "油条", "酱肉", "腌菜", "酱菜"]
    KEYWORDS_CLIMATE = ["取暖", "暖气", "空调", "羽绒服", "取暖器", "地暖"]
    KEYWORDS_CULTURE = ["方言", "习俗", "过年", "小年", "冬至", "小年"]

    def __init__(self):
        super().__init__()
        self.mock_data = self._generate_mock_data()

    def _generate_mock_data(self) -> List[Dict[str, Any]]:
        data = []
        
        all_cities = [(city, "south") for city in CITIES_SOUTH] + \
                     [(city, "north") for city in CITIES_NORTH]
        
        for city, region in all_cities:
            food_preferences = self._generate_food_preferences(region)
            climate_behavior = self._generate_climate_behavior(region, city)
            culture_aspects = self._generate_culture_aspects(region, city)
            
            data.append({
                "city": city,
                "region": region,
                "fetch_time": datetime.now().isoformat(),
                "food_preferences": food_preferences,
                "climate_behavior": climate_behavior,
                "culture_aspects": culture_aspects,
                "sample_posts": self._generate_sample_posts(region, city, 10)
            })
        
        return data

    def _generate_food_preferences(self, region: str) -> Dict[str, Any]:
        if region == "south":
            return {
                "sweet_food_ratio": random.uniform(0.65, 0.85),
                "salty_food_ratio": random.uniform(0.15, 0.35),
                "spicy_food_ratio": random.uniform(0.40, 0.70),
                "light_food_ratio": random.uniform(0.60, 0.90),
                "top_foods": ["糖水", "早茶", "白切鸡", "清蒸鱼", "粽子甜"],
                "discussion_volume": random.randint(5000, 15000)
            }
        else:
            return {
                "sweet_food_ratio": random.uniform(0.35, 0.55),
                "salty_food_ratio": random.uniform(0.45, 0.65),
                "spicy_food_ratio": random.uniform(0.20, 0.40),
                "light_food_ratio": random.uniform(0.30, 0.50),
                "top_foods": ["饺子", "面条", "包子", "粽子咸", "煎饼"],
                "discussion_volume": random.randint(4000, 12000)
            }

    def _generate_climate_behavior(self, region: str, city: str) -> Dict[str, Any]:
        if region == "north":
            return {
                "heating_method": "集中供暖",
                "heating_discussion_ratio": random.uniform(0.70, 0.90),
                "winter_clothing_discussion": random.randint(3000, 8000),
                "heating_cost_mentions": random.randint(1000, 3000),
                "preferred_temp": random.randint(18, 24),
                "air_conditioner_usage_winter": random.uniform(0.30, 0.50)
            }
        else:
            return {
                "heating_method": "空调/取暖器",
                "heating_discussion_ratio": random.uniform(0.20, 0.40),
                "winter_clothing_discussion": random.randint(1000, 4000),
                "heating_cost_mentions": random.randint(200, 800),
                "preferred_temp": random.randint(20, 26),
                "air_conditioner_usage_winter": random.uniform(0.60, 0.90)
            }

    def _generate_culture_aspects(self, region: str, city: str) -> Dict[str, Any]:
        if region == "north":
            return {
                "dialect_mentions": random.randint(2000, 5000),
                "custom_discussion_volume": random.randint(3000, 6000),
                "xiaonian_date": "腊月二十三",
                "dumpling_importance": random.uniform(0.85, 0.95),
                "festival_traditions": {
                    "spring_festival": ["吃饺子", "贴春联", "守岁"],
                    "mid_autumn": ["吃月饼", "赏月"],
                    "dragon_boat": ["吃粽子", "赛龙舟"]
                }
            }
        else:
            return {
                "dialect_mentions": random.randint(3000, 7000),
                "custom_discussion_volume": random.randint(4000, 8000),
                "xiaonian_date": "腊月二十四",
                "dumpling_importance": random.uniform(0.40, 0.60),
                "festival_traditions": {
                    "spring_festival": ["吃汤圆", "逛花市", "舞狮"],
                    "mid_autumn": ["吃月饼", "赏月", "吃柚子"],
                    "dragon_boat": ["吃粽子", "赛龙舟", "洗龙舟水"]
                }
            }

    def _generate_sample_posts(self, region: str, city: str, count: int) -> List[Dict[str, Any]]:
        posts = []
        post_templates = {
            "south": [
                "今天喝了碗糖水，感觉整个人都舒服了",
                "甜豆花才是正宗的，咸豆花是什么黑暗料理",
                "冬至要吃汤圆，团团圆圆",
                "我们这里小年是腊月二十四哦",
                "冬天用取暖器太干了，还是空调舒服",
                "早茶真的是广州人的灵魂",
                "粽子当然是甜的好吃",
                "今天的清蒸鱼做得特别鲜",
                "方言真的是我们的文化瑰宝",
                "过年要逛花市，买年桔"
            ],
            "north": [
                "今天包了饺子，家里人都爱吃",
                "咸粽子才是正统，甜粽子接受不了",
                "冬至吃饺子，不然会冻耳朵",
                "我们小年是腊月二十三",
                "集中供暖真的太舒服了，室内穿短袖",
                "煎饼果子来一套，早餐标配",
                "面条是我们的主食，天天吃都不腻",
                "酱牛肉配白酒，绝了",
                "东北话真的自带幽默buff",
                "过年要吃团圆饭，包饺子守岁"
            ]
        }

        templates = post_templates[region]
        platforms = self.PLATFORMS

        for i in range(count):
            posts.append({
                "post_id": f"mock_{city}_{i}",
                "platform": random.choice(platforms),
                "content": random.choice(templates),
                "likes": random.randint(10, 1000),
                "comments": random.randint(0, 200),
                "shares": random.randint(0, 100),
                "post_time": (datetime.now() - timedelta(days=random.randint(1, 30))).isoformat(),
                "region": region,
                "city": city
            })

        return posts

    def fetch_data(self, **kwargs) -> List[Dict[str, Any]]:
        return self.mock_data

    def save_data(self, data: List[Dict[str, Any]], filepath: str = None):
        if filepath is None:
            filepath = DATA_DIR / "social_media_data.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"Social media data saved to {filepath}")
