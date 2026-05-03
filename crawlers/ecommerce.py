import json
import random
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

from crawlers.base import BaseCrawler
from config.settings import (
    CITIES_SOUTH, CITIES_NORTH, PROVINCES_SOUTH, PROVINCES_NORTH, DATA_DIR
)


class EcommerceCrawler(BaseCrawler):
    PLATFORMS = ["淘宝", "京东", "拼多多", "天猫", "美团优选"]
    
    PRODUCT_CATEGORIES = {
        "food": {
            "sweet": ["甜粽子", "汤圆", "糖水罐头", "蜜饯", "巧克力"],
            "salty": ["咸粽子", "酱肉", "腌菜", "咸鸭蛋", "酱菜"],
            "spicy": ["火锅底料", "麻辣烫调料", "辣椒酱", "鸭脖"],
            "light": ["燕窝", "银耳", "莲子", "煲汤材料"]
        },
        "clothing": {
            "winter": ["羽绒服", "棉服", "保暖内衣", "雪地靴", "暖宝宝"],
            "summer": ["短袖", "短裤", "凉鞋", "空调衫", "防晒衣"]
        },
        "home": {
            "heating": ["取暖器", "电热毯", "暖风机", "暖气片", "地暖设备"],
            "cooling": ["空调", "电风扇", "凉席", "空调被", "加湿器"]
        },
        "cultural": {
            "festival": ["春联", "福字", "灯笼", "年画", "红包袋"],
            "traditional": ["茶叶", "茶具", "文房四宝", "传统糕点"]
        }
    }

    def __init__(self):
        super().__init__()
        self.mock_data = self._generate_mock_data()

    def _generate_mock_data(self) -> List[Dict[str, Any]]:
        data = []
        
        all_regions = [
            ("south", CITIES_SOUTH, PROVINCES_SOUTH),
            ("north", CITIES_NORTH, PROVINCES_NORTH)
        ]
        
        for region_name, cities, provinces in all_regions:
            region_data = {
                "region": region_name,
                "cities": cities,
                "provinces": provinces,
                "fetch_time": datetime.now().isoformat(),
                "consumption_patterns": self._generate_consumption_patterns(region_name),
                "product_preferences": self._generate_product_preferences(region_name),
                "seasonal_trends": self._generate_seasonal_trends(region_name),
                "price_analysis": self._generate_price_analysis(region_name)
            }
            data.append(region_data)
        
        return data

    def _generate_consumption_patterns(self, region: str) -> Dict[str, Any]:
        if region == "south":
            return {
                "online_shopping_ratio": random.uniform(0.75, 0.85),
                "average_order_value": random.randint(180, 280),
                "favorite_categories": ["食品饮料", "服饰鞋包", "家居用品", "美妆个护"],
                "peak_shopping_hours": ["20:00-22:00", "12:00-14:00"],
                "mobile_shopping_ratio": random.uniform(0.85, 0.95),
                "promotion_sensitivity": random.uniform(0.60, 0.80)
            }
        else:
            return {
                "online_shopping_ratio": random.uniform(0.65, 0.75),
                "average_order_value": random.randint(150, 230),
                "favorite_categories": ["食品饮料", "服饰鞋包", "家用电器", "母婴用品"],
                "peak_shopping_hours": ["19:00-21:00", "11:00-13:00"],
                "mobile_shopping_ratio": random.uniform(0.80, 0.90),
                "promotion_sensitivity": random.uniform(0.70, 0.90)
            }

    def _generate_product_preferences(self, region: str) -> Dict[str, Any]:
        if region == "south":
            return {
                "food": {
                    "sweet_ratio": random.uniform(0.55, 0.75),
                    "salty_ratio": random.uniform(0.25, 0.45),
                    "spicy_ratio": random.uniform(0.45, 0.65),
                    "light_ratio": random.uniform(0.60, 0.80),
                    "top_products": ["糖水罐头", "广式月饼", "潮汕牛肉丸", "早茶点心"]
                },
                "clothing": {
                    "summer_clothing_ratio": random.uniform(0.55, 0.65),
                    "winter_clothing_ratio": random.uniform(0.35, 0.45),
                    "light_jacket_usage": random.uniform(0.80, 0.95),
                    "down_jacket_usage": random.uniform(0.40, 0.60)
                },
                "home": {
                    "cooling_priority": random.uniform(0.70, 0.90),
                    "heating_priority": random.uniform(0.10, 0.30),
                    "popular_heating": ["空调", "取暖器", "电热油汀"],
                    "popular_cooling": ["空调", "电风扇", "凉席"]
                }
            }
        else:
            return {
                "food": {
                    "sweet_ratio": random.uniform(0.35, 0.55),
                    "salty_ratio": random.uniform(0.45, 0.65),
                    "spicy_ratio": random.uniform(0.30, 0.50),
                    "light_ratio": random.uniform(0.25, 0.45),
                    "top_products": ["饺子粉", "东北大米", "酱牛肉", "面食"]
                },
                "clothing": {
                    "summer_clothing_ratio": random.uniform(0.40, 0.50),
                    "winter_clothing_ratio": random.uniform(0.50, 0.60),
                    "light_jacket_usage": random.uniform(0.50, 0.70),
                    "down_jacket_usage": random.uniform(0.85, 0.98)
                },
                "home": {
                    "cooling_priority": random.uniform(0.30, 0.50),
                    "heating_priority": random.uniform(0.50, 0.70),
                    "popular_heating": ["集中供暖", "壁挂炉", "电暖器"],
                    "popular_cooling": ["空调", "电风扇"]
                }
            }

    def _generate_seasonal_trends(self, region: str) -> Dict[str, Any]:
        months = ["1月", "2月", "3月", "4月", "5月", "6月", 
                  "7月", "8月", "9月", "10月", "11月", "12月"]
        
        if region == "south":
            return {
                "heating_sales": {
                    month: random.randint(500, 2000) if month in ["11月", "12月", "1月", "2月"] 
                    else random.randint(100, 500)
                    for month in months
                },
                "cooling_sales": {
                    month: random.randint(2000, 5000) if month in ["5月", "6月", "7月", "8月", "9月"]
                    else random.randint(500, 1500)
                    for month in months
                },
                "seasonal_food": {
                    "粽子_sales": {
                        month: random.randint(3000, 8000) if month == "5月"
                        else random.randint(500, 1500)
                        for month in months
                    },
                    "月饼_sales": {
                        month: random.randint(5000, 12000) if month == "9月"
                        else random.randint(300, 1000)
                        for month in months
                    }
                }
            }
        else:
            return {
                "heating_sales": {
                    month: random.randint(3000, 8000) if month in ["10月", "11月", "12月", "1月", "2月", "3月"]
                    else random.randint(200, 800)
                    for month in months
                },
                "cooling_sales": {
                    month: random.randint(1500, 4000) if month in ["6月", "7月", "8月"]
                    else random.randint(300, 1000)
                    for month in months
                },
                "seasonal_food": {
                    "粽子_sales": {
                        month: random.randint(2000, 6000) if month == "5月"
                        else random.randint(300, 1000)
                        for month in months
                    },
                    "月饼_sales": {
                        month: random.randint(4000, 10000) if month == "9月"
                        else random.randint(200, 800)
                        for month in months
                    }
                }
            }

    def _generate_price_analysis(self, region: str) -> Dict[str, Any]:
        return {
            "heating_cost": {
                "per_month": random.randint(300, 500) if region == "south" else random.randint(400, 600),
                "per_season": random.randint(800, 1500) if region == "south" else random.randint(2000, 3500)
            },
            "cooling_cost": {
                "per_month": random.randint(200, 400) if region == "south" else random.randint(150, 300),
                "per_season": random.randint(800, 1500) if region == "south" else random.randint(500, 1000)
            },
            "price_sensitivity": random.uniform(0.65, 0.85),
            "brand_preference": random.uniform(0.40, 0.60)
        }

    def fetch_data(self, **kwargs) -> List[Dict[str, Any]]:
        return self.mock_data

    def save_data(self, data: List[Dict[str, Any]], filepath: str = None):
        if filepath is None:
            filepath = DATA_DIR / "ecommerce_data.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"Ecommerce data saved to {filepath}")
