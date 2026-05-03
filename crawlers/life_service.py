import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
from pathlib import Path

from crawlers.base import BaseCrawler
from config.settings import (
    CITIES_SOUTH, CITIES_NORTH, DATA_DIR
)


class LifeServiceCrawler(BaseCrawler):
    PLATFORMS = ["美团", "饿了么", "大众点评", "携程", "飞猪"]
    
    SERVICE_CATEGORIES = {
        "food_delivery": ["早餐", "午餐", "晚餐", "夜宵", "下午茶"],
        "restaurant": ["川菜馆", "粤菜馆", "湘菜馆", "东北菜馆", "火锅店"],
        "transportation": ["网约车", "共享单车", "地铁", "公交", "出租车"],
        "accommodation": ["酒店", "民宿", "短租", "长租"],
        "healthcare": ["医院", "诊所", "药店", "体检中心"],
        "entertainment": ["电影院", "KTV", "酒吧", "健身", "美容"]
    }

    def __init__(self):
        super().__init__()
        self.mock_data = self._generate_mock_data()

    def _generate_mock_data(self) -> List[Dict[str, Any]]:
        data = []
        
        all_cities = [(city, "south") for city in CITIES_SOUTH] + \
                     [(city, "north") for city in CITIES_NORTH]
        
        for city, region in all_cities:
            city_data = {
                "city": city,
                "region": region,
                "fetch_time": datetime.now().isoformat(),
                "food_services": self._generate_food_services(region, city),
                "transportation": self._generate_transportation(region, city),
                "lifestyle_patterns": self._generate_lifestyle_patterns(region, city),
                "seasonal_services": self._generate_seasonal_services(region, city)
            }
            data.append(city_data)
        
        return data

    def _generate_food_services(self, region: str, city: str) -> Dict[str, Any]:
        if region == "south":
            return {
                "restaurant_types": {
                    "粤菜馆": random.randint(800, 1500),
                    "火锅店": random.randint(500, 1000),
                    "湘菜馆": random.randint(400, 800),
                    "川菜馆": random.randint(300, 700),
                    "东北菜馆": random.randint(50, 200)
                },
                "delivery_preferences": {
                    "午餐_ratio": random.uniform(0.35, 0.45),
                    "dinner_ratio": random.uniform(0.40, 0.50),
                    "breakfast_ratio": random.uniform(0.08, 0.12),
                    "night_snack_ratio": random.uniform(0.10, 0.18),
                    "afternoon_tea_ratio": random.uniform(0.08, 0.15)
                },
                "popular_dishes": {
                    "top_5": ["白切鸡", "清蒸鱼", "肠粉", "烧腊", "糖水"],
                    "avg_price_per_dish": random.randint(35, 55)
                },
                "peak_hours": {
                    "lunch": ["11:30", "12:00", "12:30"],
                    "dinner": ["18:00", "18:30", "19:00", "19:30"],
                    "night_snack": ["22:00", "22:30", "23:00"]
                }
            }
        else:
            return {
                "restaurant_types": {
                    "东北菜馆": random.randint(600, 1200),
                    "川菜馆": random.randint(500, 1000),
                    "火锅店": random.randint(400, 900),
                    "湘菜馆": random.randint(200, 500),
                    "粤菜馆": random.randint(100, 300)
                },
                "delivery_preferences": {
                    "午餐_ratio": random.uniform(0.30, 0.40),
                    "dinner_ratio": random.uniform(0.45, 0.55),
                    "breakfast_ratio": random.uniform(0.05, 0.10),
                    "night_snack_ratio": random.uniform(0.05, 0.12),
                    "afternoon_tea_ratio": random.uniform(0.02, 0.06)
                },
                "popular_dishes": {
                    "top_5": ["饺子", "面条", "包子", "锅包肉", "地三鲜"],
                    "avg_price_per_dish": random.randint(25, 45)
                },
                "peak_hours": {
                    "lunch": ["11:30", "12:00", "12:30"],
                    "dinner": ["17:30", "18:00", "18:30", "19:00"],
                    "night_snack": ["21:30", "22:00", "22:30"]
                }
            }

    def _generate_transportation(self, region: str, city: str) -> Dict[str, Any]:
        return {
            "commute_patterns": {
                "avg_commute_time": random.randint(35, 65),
                "public_transport_ratio": random.uniform(0.40, 0.60),
                "private_car_ratio": random.uniform(0.25, 0.40),
                "ride_sharing_ratio": random.uniform(0.15, 0.25),
                "bike_sharing_ratio": random.uniform(0.05, 0.15)
            },
            "seasonal_variation": {
                "winter_ride_sharing_increase": random.uniform(0.20, 0.40) if region == "north" else random.uniform(0.05, 0.15),
                "summer_public_transport_decrease": random.uniform(0.05, 0.15) if region == "south" else random.uniform(0.02, 0.08)
            },
            "transportation_costs": {
                "avg_monthly_public_transport": random.randint(150, 300),
                "avg_monthly_ride_sharing": random.randint(200, 400),
                "avg_monthly_parking": random.randint(300, 800)
            }
        }

    def _generate_lifestyle_patterns(self, region: str, city: str) -> Dict[str, Any]:
        if region == "south":
            return {
                "daily_routine": {
                    "wake_up_time": "7:00-7:30",
                    "lunch_time": "12:00-12:30",
                    "dinner_time": "18:30-19:30",
                    "sleep_time": "23:00-24:00"
                },
                "weekend_activities": {
                    "morning": ["早茶", "晨运", "市场买菜"],
                    "afternoon": ["逛街", "下午茶", "公园"],
                    "evening": ["聚餐", "看电影", "逛夜市"]
                },
                "healthcare_preferences": {
                    "traditional_chinese_medicine_ratio": random.uniform(0.40, 0.60),
                    "hospital_visit_frequency": "每季度1-2次",
                    "health_consciousness": random.uniform(0.65, 0.85)
                },
                "social_activities": {
                    "dining_out_frequency": random.uniform(2, 4),
                    "ktv_popularity": random.uniform(0.40, 0.60),
                    "tea_house_popularity": random.uniform(0.70, 0.90)
                }
            }
        else:
            return {
                "daily_routine": {
                    "wake_up_time": "6:30-7:00",
                    "lunch_time": "11:30-12:00",
                    "dinner_time": "17:30-18:30",
                    "sleep_time": "22:00-23:00"
                },
                "weekend_activities": {
                    "morning": ["晨练", "市场买菜", "做家务"],
                    "afternoon": ["逛街", "超市购物", "家庭聚餐"],
                    "evening": ["看电视", "家庭聚会", "散步"]
                },
                "healthcare_preferences": {
                    "traditional_chinese_medicine_ratio": random.uniform(0.25, 0.45),
                    "hospital_visit_frequency": "每半年1-2次",
                    "health_consciousness": random.uniform(0.50, 0.70)
                },
                "social_activities": {
                    "dining_out_frequency": random.uniform(1, 3),
                    "ktv_popularity": random.uniform(0.50, 0.70),
                    "tea_house_popularity": random.uniform(0.30, 0.50)
                }
            }

    def _generate_seasonal_services(self, region: str, city: str) -> Dict[str, Any]:
        seasons = ["春季", "夏季", "秋季", "冬季"]
        
        if region == "south":
            return {
                "heating_services": {
                    "demand_ratio": random.uniform(0.15, 0.35),
                    "popular_services": ["空调制热", "电热毯", "取暖器"],
                    "peak_demand_months": ["12月", "1月", "2月"]
                },
                "cooling_services": {
                    "demand_ratio": random.uniform(0.85, 0.95),
                    "popular_services": ["空调制冷", "电风扇", "凉席"],
                    "peak_demand_months": ["6月", "7月", "8月", "9月"]
                },
                "seasonal_activities": {
                    "春季": ["踏青", "赏花", "春游"],
                    "夏季": ["游泳", "避暑", "夜生活"],
                    "秋季": ["登高", "赏菊", "秋游"],
                    "冬季": ["泡温泉", "吃火锅", "逛花市"]
                }
            }
        else:
            return {
                "heating_services": {
                    "demand_ratio": random.uniform(0.90, 1.0),
                    "popular_services": ["集中供暖", "壁挂炉", "电暖器"],
                    "peak_demand_months": ["11月", "12月", "1月", "2月", "3月"]
                },
                "cooling_services": {
                    "demand_ratio": random.uniform(0.40, 0.60),
                    "popular_services": ["空调制冷", "电风扇"],
                    "peak_demand_months": ["7月", "8月"]
                },
                "seasonal_activities": {
                    "春季": ["踏青", "赏花", "植树"],
                    "夏季": ["游泳", "避暑", "夜市"],
                    "秋季": ["丰收", "赏红叶", "秋收"],
                    "冬季": ["滑雪", "滑冰", "吃火锅"]
                }
            }

    def fetch_data(self, **kwargs) -> List[Dict[str, Any]]:
        return self.mock_data

    def save_data(self, data: List[Dict[str, Any]], filepath: str = None):
        if filepath is None:
            filepath = DATA_DIR / "life_service_data.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"Life service data saved to {filepath}")
