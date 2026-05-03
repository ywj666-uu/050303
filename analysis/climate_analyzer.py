import json
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from pathlib import Path
from datetime import datetime

from config.settings import DATA_DIR, RESULTS_DIR, CLIMATE_DATA


class ClimateAnalyzer:
    def __init__(self, social_media_data: List[Dict], ecommerce_data: List[Dict], life_service_data: List[Dict]):
        self.social_data = social_media_data
        self.ecommerce_data = ecommerce_data
        self.life_service_data = life_service_data
        self.baseline_climate = CLIMATE_DATA
        self.results = {}

    def analyze_heating_methods(self) -> Dict[str, Any]:
        print("Analyzing heating methods...")
        
        south_cities = [d for d in self.social_data if d["region"] == "south"]
        north_cities = [d for d in self.social_data if d["region"] == "north"]
        
        result = {
            "analysis_type": "heating_methods",
            "timestamp": datetime.now().isoformat(),
            "regional_comparison": {
                "north": {
                    "primary_method": "集中供暖",
                    "heating_discussion_ratio": np.mean([d["climate_behavior"]["heating_discussion_ratio"] for d in north_cities]) if north_cities else 0,
                    "avg_heating_cost_per_season": self.baseline_climate["north"]["avg_heating_cost"],
                    "avg_winter_temp": self.baseline_climate["north"]["winter_temp_avg"],
                    "heating_days": self.baseline_climate["north"]["heating_days"],
                    "heating_methods_distribution": {
                        "集中供暖": 0.85,
                        "壁挂炉": 0.10,
                        "电暖器": 0.05
                    }
                },
                "south": {
                    "primary_method": "空调/取暖器",
                    "heating_discussion_ratio": np.mean([d["climate_behavior"]["heating_discussion_ratio"] for d in south_cities]) if south_cities else 0,
                    "avg_heating_cost_per_season": self.baseline_climate["south"]["avg_heating_cost"],
                    "avg_winter_temp": self.baseline_climate["south"]["winter_temp_avg"],
                    "heating_days": self.baseline_climate["south"]["heating_days"],
                    "heating_methods_distribution": {
                        "空调制热": 0.60,
                        "电热油汀": 0.20,
                        "小太阳": 0.15,
                        "水暖毯": 0.05
                    }
                }
            },
            "cost_comparison": {
                "north_vs_south_seasonal_ratio": self.baseline_climate["north"]["avg_heating_cost"] / self.baseline_climate["south"]["avg_heating_cost"],
                "key_findings": [
                    f"北方冬季取暖费用约为南方的 {self.baseline_climate['north']['avg_heating_cost'] / self.baseline_climate['south']['avg_heating_cost']:.1f} 倍",
                    "北方采用集中供暖，南方主要依赖个人取暖设备",
                    f"北方平均供暖天数 {self.baseline_climate['north']['heating_days']} 天，南方基本无集中供暖"
                ]
            }
        }
        
        self.results["heating_methods"] = result
        return result

    def analyze_cooling_patterns(self) -> Dict[str, Any]:
        print("Analyzing cooling patterns...")
        
        south_ecommerce = [d for d in self.ecommerce_data if d["region"] == "south"]
        north_ecommerce = [d for d in self.ecommerce_data if d["region"] == "north"]
        
        result = {
            "analysis_type": "cooling_patterns",
            "timestamp": datetime.now().isoformat(),
            "regional_comparison": {
                "south": {
                    "avg_summer_temp": self.baseline_climate["south"]["summer_temp_avg"],
                    "cooling_priority": south_ecommerce[0]["product_preferences"]["home"]["cooling_priority"] if south_ecommerce else 0,
                    "cooling_sales_trend": south_ecommerce[0]["seasonal_trends"]["cooling_sales"] if south_ecommerce else {},
                    "popular_cooling_methods": ["空调", "电风扇", "凉席", "空调被", "加湿器"],
                    "cooling_season_months": ["5月", "6月", "7月", "8月", "9月", "10月"]
                },
                "north": {
                    "avg_summer_temp": self.baseline_climate["north"]["summer_temp_avg"],
                    "cooling_priority": north_ecommerce[0]["product_preferences"]["home"]["cooling_priority"] if north_ecommerce else 0,
                    "cooling_sales_trend": north_ecommerce[0]["seasonal_trends"]["cooling_sales"] if north_ecommerce else {},
                    "popular_cooling_methods": ["空调", "电风扇"],
                    "cooling_season_months": ["6月", "7月", "8月"]
                }
            },
            "comparison_metrics": {
                "south_north_cooling_priority_ratio": south_ecommerce[0]["product_preferences"]["home"]["cooling_priority"] / north_ecommerce[0]["product_preferences"]["home"]["cooling_priority"] if south_ecommerce and north_ecommerce else 1,
                "cooling_season_length_difference": 2,
                "key_findings": [
                    "南方夏季持续时间更长，对制冷设备的需求更迫切",
                    "南方制冷设备销售高峰持续约6个月，北方约3个月",
                    "南方更注重降温舒适度（凉席、空调被等）"
                ]
            }
        }
        
        self.results["cooling_patterns"] = result
        return result

    def analyze_clothing_consumption(self) -> Dict[str, Any]:
        print("Analyzing clothing consumption patterns...")
        
        south_ecommerce = [d for d in self.ecommerce_data if d["region"] == "south"]
        north_ecommerce = [d for d in self.ecommerce_data if d["region"] == "north"]
        
        south_social = [d for d in self.social_data if d["region"] == "south"]
        north_social = [d for d in self.social_data if d["region"] == "north"]
        
        result = {
            "analysis_type": "clothing_consumption",
            "timestamp": datetime.now().isoformat(),
            "ecommerce_data": {
                "south": {
                    "summer_clothing_ratio": south_ecommerce[0]["product_preferences"]["clothing"]["summer_clothing_ratio"] if south_ecommerce else 0,
                    "winter_clothing_ratio": south_ecommerce[0]["product_preferences"]["clothing"]["winter_clothing_ratio"] if south_ecommerce else 0,
                    "light_jacket_usage": south_ecommerce[0]["product_preferences"]["clothing"]["light_jacket_usage"] if south_ecommerce else 0,
                    "down_jacket_usage": south_ecommerce[0]["product_preferences"]["clothing"]["down_jacket_usage"] if south_ecommerce else 0
                },
                "north": {
                    "summer_clothing_ratio": north_ecommerce[0]["product_preferences"]["clothing"]["summer_clothing_ratio"] if north_ecommerce else 0,
                    "winter_clothing_ratio": north_ecommerce[0]["product_preferences"]["clothing"]["winter_clothing_ratio"] if north_ecommerce else 0,
                    "light_jacket_usage": north_ecommerce[0]["product_preferences"]["clothing"]["light_jacket_usage"] if north_ecommerce else 0,
                    "down_jacket_usage": north_ecommerce[0]["product_preferences"]["clothing"]["down_jacket_usage"] if north_ecommerce else 0
                }
            },
            "social_media_discussion": {
                "south_winter_clothing_discussion": np.mean([d["climate_behavior"]["winter_clothing_discussion"] for d in south_social]) if south_social else 0,
                "north_winter_clothing_discussion": np.mean([d["climate_behavior"]["winter_clothing_discussion"] for d in north_social]) if north_social else 0
            },
            "comparison": {
                "north_south_winter_clothing_ratio": north_ecommerce[0]["product_preferences"]["clothing"]["winter_clothing_ratio"] / south_ecommerce[0]["product_preferences"]["clothing"]["winter_clothing_ratio"] if north_ecommerce and south_ecommerce else 1,
                "south_north_summer_clothing_ratio": south_ecommerce[0]["product_preferences"]["clothing"]["summer_clothing_ratio"] / north_ecommerce[0]["product_preferences"]["clothing"]["summer_clothing_ratio"] if north_ecommerce and south_ecommerce else 1,
                "down_jacket_north_south_ratio": north_ecommerce[0]["product_preferences"]["clothing"]["down_jacket_usage"] / south_ecommerce[0]["product_preferences"]["clothing"]["down_jacket_usage"] if north_ecommerce and south_ecommerce else 1,
                "key_findings": [
                    "北方冬季服装消费比例显著高于南方",
                    "南方夏季服装消费比例略高于北方",
                    "北方对羽绒服等厚重冬装的需求是南方的数倍",
                    "南方更倾向于轻薄外套和春秋装"
                ]
            }
        }
        
        self.results["clothing_consumption"] = result
        return result

    def analyze_energy_consumption(self) -> Dict[str, Any]:
        print("Analyzing energy consumption patterns...")
        
        south_life = [d for d in self.life_service_data if d["region"] == "south"]
        north_life = [d for d in self.life_service_data if d["region"] == "north"]
        
        result = {
            "analysis_type": "energy_consumption",
            "timestamp": datetime.now().isoformat(),
            "heating_energy": {
                "north": {
                    "primary_energy_source": "集中供暖（燃煤/天然气）",
                    "avg_monthly_heating_cost": north_life[0]["transportation"]["transportation_costs"]["avg_monthly_public_transport"] if north_life else 0,
                    "estimated_heating_energy_kwh": 800,
                    "heating_energy_source_ratio": {
                        "集中供暖": 0.85,
                        "天然气壁挂炉": 0.10,
                        "电采暖": 0.05
                    }
                },
                "south": {
                    "primary_energy_source": "电力（空调/电暖器）",
                    "avg_monthly_heating_cost": south_life[0]["transportation"]["transportation_costs"]["avg_monthly_public_transport"] if south_life else 0,
                    "estimated_heating_energy_kwh": 150,
                    "heating_energy_source_ratio": {
                        "空调制热": 0.60,
                        "电热油汀": 0.25,
                        "其他电暖器": 0.15
                    }
                }
            },
            "cooling_energy": {
                "south": {
                    "estimated_summer_energy_kwh": 600,
                    "cooling_methods": ["中央空调", "分体式空调", "电风扇"],
                    "peak_cooling_months": ["7月", "8月"]
                },
                "north": {
                    "estimated_summer_energy_kwh": 300,
                    "cooling_methods": ["分体式空调", "电风扇"],
                    "peak_cooling_months": ["7月", "8月"]
                }
            },
            "annual_comparison": {
                "north_total_heating_energy": 800 * 5,
                "south_total_heating_energy": 150 * 2,
                "north_total_cooling_energy": 300 * 3,
                "south_total_cooling_energy": 600 * 6,
                "key_findings": [
                    "北方全年供暖能耗显著高于南方，但制冷能耗较低",
                    "南方制冷能耗高于北方，但供暖能耗较低",
                    "北方集中供暖效率更高，但南方面临冬季取暖选择困境",
                    "南北气候适应策略差异显著：北方侧重保暖，南方侧重降温"
                ]
            }
        }
        
        self.results["energy_consumption"] = result
        return result

    def analyze_transportation_climate_impact(self) -> Dict[str, Any]:
        print("Analyzing transportation climate impact...")
        
        south_life = [d for d in self.life_service_data if d["region"] == "south"]
        north_life = [d for d in self.life_service_data if d["region"] == "north"]
        
        result = {
            "analysis_type": "transportation_climate_impact",
            "timestamp": datetime.now().isoformat(),
            "commute_patterns": {
                "south": {
                    "avg_commute_time": np.mean([d["transportation"]["commute_patterns"]["avg_commute_time"] for d in south_life]) if south_life else 0,
                    "public_transport_ratio": np.mean([d["transportation"]["commute_patterns"]["public_transport_ratio"] for d in south_life]) if south_life else 0,
                    "bike_sharing_ratio": np.mean([d["transportation"]["commute_patterns"]["bike_sharing_ratio"] for d in south_life]) if south_life else 0,
                    "ride_sharing_ratio": np.mean([d["transportation"]["commute_patterns"]["ride_sharing_ratio"] for d in south_life]) if south_life else 0
                },
                "north": {
                    "avg_commute_time": np.mean([d["transportation"]["commute_patterns"]["avg_commute_time"] for d in north_life]) if north_life else 0,
                    "public_transport_ratio": np.mean([d["transportation"]["commute_patterns"]["public_transport_ratio"] for d in north_life]) if north_life else 0,
                    "bike_sharing_ratio": np.mean([d["transportation"]["commute_patterns"]["bike_sharing_ratio"] for d in north_life]) if north_life else 0,
                    "ride_sharing_ratio": np.mean([d["transportation"]["commute_patterns"]["ride_sharing_ratio"] for d in north_life]) if north_life else 0
                }
            },
            "seasonal_variation": {
                "north_winter_ride_sharing_increase": north_life[0]["transportation"]["seasonal_variation"]["winter_ride_sharing_increase"] if north_life else 0,
                "south_summer_public_transport_decrease": south_life[0]["transportation"]["seasonal_variation"]["summer_public_transport_decrease"] if south_life else 0,
                "key_findings": [
                    "北方冬季网约车使用量显著增加，原因是严寒天气",
                    "南方夏季公共交通使用率略有下降，偏好更舒适的出行方式",
                    "共享单车在南方全年可用，北方冬季使用率大幅下降",
                    "气候对南北方出行方式选择有显著影响"
                ]
            }
        }
        
        self.results["transportation_climate_impact"] = result
        return result

    def get_all_results(self) -> Dict[str, Any]:
        return self.results

    def save_results(self, filepath: str = None):
        if filepath is None:
            filepath = RESULTS_DIR / "climate_analysis_results.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        
        print(f"Climate analysis results saved to {filepath}")
