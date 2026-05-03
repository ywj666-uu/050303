import json
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from pathlib import Path
from collections import Counter
from datetime import datetime

from config.settings import DATA_DIR, RESULTS_DIR


class FoodAnalyzer:
    def __init__(self, social_media_data: List[Dict], ecommerce_data: List[Dict], life_service_data: List[Dict]):
        self.social_data = social_media_data
        self.ecommerce_data = ecommerce_data
        self.life_service_data = life_service_data
        self.results = {}

    def analyze_sweet_salty_preferences(self) -> Dict[str, Any]:
        print("Analyzing sweet/salty food preferences...")
        
        south_cities = [d for d in self.social_data if d["region"] == "south"]
        north_cities = [d for d in self.social_data if d["region"] == "north"]
        
        south_sweet_ratio = np.mean([d["food_preferences"]["sweet_food_ratio"] for d in south_cities])
        south_salty_ratio = np.mean([d["food_preferences"]["salty_food_ratio"] for d in south_cities])
        north_sweet_ratio = np.mean([d["food_preferences"]["sweet_food_ratio"] for d in north_cities])
        north_salty_ratio = np.mean([d["food_preferences"]["salty_food_ratio"] for d in north_cities])
        
        city_data = []
        for city in self.social_data:
            city_data.append({
                "city": city["city"],
                "region": city["region"],
                "sweet_ratio": city["food_preferences"]["sweet_food_ratio"],
                "salty_ratio": city["food_preferences"]["salty_food_ratio"],
                "spicy_ratio": city["food_preferences"]["spicy_food_ratio"],
                "light_ratio": city["food_preferences"]["light_food_ratio"],
                "discussion_volume": city["food_preferences"]["discussion_volume"]
            })
        
        result = {
            "analysis_type": "sweet_salty_preferences",
            "timestamp": datetime.now().isoformat(),
            "regional_summary": {
                "south": {
                    "sweet_ratio_avg": float(south_sweet_ratio),
                    "salty_ratio_avg": float(south_salty_ratio),
                    "sweet_salty_ratio": float(south_sweet_ratio / south_salty_ratio),
                    "top_foods": south_cities[0]["food_preferences"]["top_foods"] if south_cities else []
                },
                "north": {
                    "sweet_ratio_avg": float(north_sweet_ratio),
                    "salty_ratio_avg": float(north_salty_ratio),
                    "sweet_salty_ratio": float(north_sweet_ratio / north_salty_ratio),
                    "top_foods": north_cities[0]["food_preferences"]["top_foods"] if north_cities else []
                },
                "comparison": {
                    "south_north_sweet_ratio": float(south_sweet_ratio / north_sweet_ratio),
                    "north_south_salty_ratio": float(north_salty_ratio / south_salty_ratio),
                    "key_findings": [
                        f"南方对甜食的偏好度是北方的 {south_sweet_ratio/north_sweet_ratio:.2f} 倍",
                        f"北方对咸食的偏好度是南方的 {north_salty_ratio/south_salty_ratio:.2f} 倍",
                        "南方更倾向于清淡、甜味食物，北方更倾向于咸味、面食"
                    ]
                }
            },
            "city_level_data": city_data,
            "heatmap_ready_data": self._prepare_heatmap_data(city_data)
        }
        
        self.results["sweet_salty_preferences"] = result
        return result

    def _prepare_heatmap_data(self, city_data: List[Dict]) -> Dict[str, Any]:
        cities_lat_lng = {
            "北京": [39.9042, 116.4074], "上海": [31.2304, 121.4737],
            "广州": [23.1291, 113.2644], "深圳": [22.5431, 114.0579],
            "成都": [30.5728, 104.0668], "重庆": [29.4316, 106.9123],
            "杭州": [30.2741, 120.1551], "南京": [32.0603, 118.7969],
            "武汉": [30.5928, 114.3055], "西安": [34.3416, 108.9398],
            "天津": [39.0842, 117.2009], "苏州": [31.2989, 120.5853],
            "长沙": [28.2282, 112.9388], "郑州": [34.7466, 113.6254],
            "东莞": [23.0207, 113.7518], "青岛": [36.0671, 120.3826],
            "沈阳": [41.8057, 123.4315], "宁波": [29.8683, 121.5440],
            "昆明": [25.0389, 102.7183], "大连": [38.9140, 121.6147],
            "厦门": [24.4798, 118.0894], "济南": [36.6512, 117.1201],
            "哈尔滨": [45.8038, 126.5350], "福州": [26.0745, 119.2965],
            "长春": [43.8171, 125.3235], "石家庄": [38.0428, 114.5149],
            "合肥": [31.8206, 117.2272], "南昌": [28.6820, 115.8579],
            "南宁": [22.8170, 108.3665], "贵阳": [26.6470, 106.6302],
            "兰州": [36.0611, 103.8343], "太原": [37.8706, 112.5489],
            "海口": [20.0440, 110.1999], "呼和浩特": [40.8414, 111.7519],
            "乌鲁木齐": [43.8256, 87.6168], "西宁": [36.6171, 101.7782],
            "银川": [38.4872, 106.2309], "三亚": [18.2528, 109.5119]
        }
        
        heatmap_points = []
        for city in city_data:
            if city["city"] in cities_lat_lng:
                lat, lng = cities_lat_lng[city["city"]]
                heatmap_points.append({
                    "city": city["city"],
                    "region": city["region"],
                    "lat": lat,
                    "lng": lng,
                    "sweet_ratio": city["sweet_ratio"],
                    "salty_ratio": city["salty_ratio"],
                    "weight": city["discussion_volume"]
                })
        
        return {
            "points": heatmap_points,
            "metric": "sweet_salty_ratio",
            "gradient": ["#00FF00", "#FFFF00", "#FF0000"]
        }

    def analyze_food_delivery_patterns(self) -> Dict[str, Any]:
        print("Analyzing food delivery patterns...")
        
        south_data = [d for d in self.life_service_data if d["region"] == "south"]
        north_data = [d for d in self.life_service_data if d["region"] == "north"]
        
        if not south_data or not north_data:
            return {"error": "Insufficient data"}
        
        result = {
            "analysis_type": "food_delivery_patterns",
            "timestamp": datetime.now().isoformat(),
            "regional_comparison": {
                "south": {
                    "lunch_ratio": np.mean([d["food_services"]["delivery_preferences"]["lunch_ratio"] for d in south_data]),
                    "dinner_ratio": np.mean([d["food_services"]["delivery_preferences"]["dinner_ratio"] for d in south_data]),
                    "night_snack_ratio": np.mean([d["food_services"]["delivery_preferences"]["night_snack_ratio"] for d in south_data]),
                    "afternoon_tea_ratio": np.mean([d["food_services"]["delivery_preferences"]["afternoon_tea_ratio"] for d in south_data]),
                    "popular_dishes": south_data[0]["food_services"]["popular_dishes"]["top_5"],
                    "avg_price": south_data[0]["food_services"]["popular_dishes"]["avg_price_per_dish"]
                },
                "north": {
                    "lunch_ratio": np.mean([d["food_services"]["delivery_preferences"]["lunch_ratio"] for d in north_data]),
                    "dinner_ratio": np.mean([d["food_services"]["delivery_preferences"]["dinner_ratio"] for d in north_data]),
                    "night_snack_ratio": np.mean([d["food_services"]["delivery_preferences"]["night_snack_ratio"] for d in north_data]),
                    "afternoon_tea_ratio": np.mean([d["food_services"]["delivery_preferences"]["afternoon_tea_ratio"] for d in north_data]),
                    "popular_dishes": north_data[0]["food_services"]["popular_dishes"]["top_5"],
                    "avg_price": north_data[0]["food_services"]["popular_dishes"]["avg_price_per_dish"]
                }
            },
            "key_insights": [
                "南方夜宵和下午茶消费比例显著高于北方",
                "南方人均餐饮消费略高于北方",
                "南北方晚餐都是外卖高峰时段"
            ]
        }
        
        self.results["food_delivery_patterns"] = result
        return result

    def analyze_ecommerce_food_trends(self) -> Dict[str, Any]:
        print("Analyzing ecommerce food trends...")
        
        south_data = [d for d in self.ecommerce_data if d["region"] == "south"]
        north_data = [d for d in self.ecommerce_data if d["region"] == "north"]
        
        if not south_data or not north_data:
            return {"error": "Insufficient data"}
        
        result = {
            "analysis_type": "ecommerce_food_trends",
            "timestamp": datetime.now().isoformat(),
            "product_preferences": {
                "south": south_data[0]["product_preferences"]["food"],
                "north": north_data[0]["product_preferences"]["food"]
            },
            "seasonal_trends": {
                "south": south_data[0]["seasonal_trends"],
                "north": north_data[0]["seasonal_trends"]
            },
            "comparison": {
                "sweet_product_south_north_ratio": south_data[0]["product_preferences"]["food"]["sweet_ratio"] / north_data[0]["product_preferences"]["food"]["sweet_ratio"],
                "salty_product_north_south_ratio": north_data[0]["product_preferences"]["food"]["salty_ratio"] / south_data[0]["product_preferences"]["food"]["salty_ratio"],
                "light_food_south_north_ratio": south_data[0]["product_preferences"]["food"]["light_ratio"] / north_data[0]["product_preferences"]["food"]["light_ratio"]
            }
        }
        
        self.results["ecommerce_food_trends"] = result
        return result

    def get_all_results(self) -> Dict[str, Any]:
        return self.results

    def save_results(self, filepath: str = None):
        if filepath is None:
            filepath = RESULTS_DIR / "food_analysis_results.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        
        print(f"Food analysis results saved to {filepath}")
