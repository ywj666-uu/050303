import json
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from pathlib import Path
from collections import Counter
from datetime import datetime

import jieba
from wordcloud import WordCloud

from config.settings import DATA_DIR, RESULTS_DIR


class CultureAnalyzer:
    def __init__(self, social_media_data: List[Dict], life_service_data: List[Dict]):
        self.social_data = social_media_data
        self.life_service_data = life_service_data
        self.results = {}

    def analyze_festival_traditions(self) -> Dict[str, Any]:
        print("Analyzing festival traditions...")
        
        south_data = [d for d in self.social_data if d["region"] == "south"]
        north_data = [d for d in self.social_data if d["region"] == "north"]
        
        result = {
            "analysis_type": "festival_traditions",
            "timestamp": datetime.now().isoformat(),
            "spring_festival": {
                "north": {
                    "xiaonian_date": "腊月二十三",
                    "key_traditions": ["吃饺子", "贴春联", "守岁", "放鞭炮", "拜年"],
                    "dumpling_importance": np.mean([d["culture_aspects"]["dumpling_importance"] for d in north_data]) if north_data else 0,
                    "custom_discussion_volume": np.mean([d["culture_aspects"]["custom_discussion_volume"] for d in north_data]) if north_data else 0
                },
                "south": {
                    "xiaonian_date": "腊月二十四",
                    "key_traditions": ["吃汤圆", "逛花市", "舞狮", "贴春联", "拜年"],
                    "dumpling_importance": np.mean([d["culture_aspects"]["dumpling_importance"] for d in south_data]) if south_data else 0,
                    "custom_discussion_volume": np.mean([d["culture_aspects"]["custom_discussion_volume"] for d in south_data]) if south_data else 0
                },
                "comparison": {
                    "xiaonian_date_difference": "北方腊月二十三，南方腊月二十四",
                    "primary_festival_food": "北方：饺子，南方：汤圆/年糕",
                    "special_traditions": "北方：包饺子守岁，南方：逛花市、行大运"
                }
            },
            "mid_autumn_festival": {
                "north": {
                    "key_traditions": ["吃月饼", "赏月", "团圆饭"],
                    "preferred_mooncake_flavors": ["五仁", "枣泥", "豆沙", "莲蓉"]
                },
                "south": {
                    "key_traditions": ["吃月饼", "赏月", "吃柚子", "提灯笼"],
                    "preferred_mooncake_flavors": ["莲蓉", "双黄白莲蓉", "流心奶黄", "冰皮月饼"]
                },
                "comparison": {
                    "mooncake_preference_difference": "北方偏好传统口味，南方偏好创新口味",
                    "additional_foods": "南方有吃柚子的传统，北方较少"
                }
            },
            "dragon_boat_festival": {
                "north": {
                    "key_traditions": ["吃粽子", "赛龙舟"],
                    "zongzi_preference": "咸粽子（肉粽、蛋黄粽）"
                },
                "south": {
                    "key_traditions": ["吃粽子", "赛龙舟", "洗龙舟水", "挂艾草"],
                    "zongzi_preference": "甜粽子（豆沙、蜜枣、莲子）为主，部分地区也吃咸粽"
                },
                "comparison": {
                    "zongzi_flavor_debate": "甜咸之争的核心战场之一",
                    "additional_traditions": "南方有更多与水相关的传统习俗"
                }
            },
            "key_insights": [
                "南北方小年日期差异是最显著的节日习俗差异之一",
                "春节主食选择：饺子（北方）vs 汤圆/年糕（南方）",
                "月饼口味偏好反映了南北饮食文化的整体差异",
                "南方节日习俗更多与水、花相关，北方更注重家庭团聚和传统仪式"
            ]
        }
        
        self.results["festival_traditions"] = result
        return result

    def analyze_dialect_usage(self) -> Dict[str, Any]:
        print("Analyzing dialect usage patterns...")
        
        south_data = [d for d in self.social_data if d["region"] == "south"]
        north_data = [d for d in self.social_data if d["region"] == "north"]
        
        result = {
            "analysis_type": "dialect_usage",
            "timestamp": datetime.now().isoformat(),
            "regional_dialect_types": {
                "north": {
                    "major_dialects": ["北方官话", "东北官话", "西北官话", "中原官话"],
                    "mutual_intelligibility": "较高，各地方言基本可互通",
                    "dialect_mention_frequency": np.mean([d["culture_aspects"]["dialect_mentions"] for d in north_data]) if north_data else 0
                },
                "south": {
                    "major_dialects": ["粤语", "吴语", "闽语", "客家话", "湘语", "赣语", "西南官话"],
                    "mutual_intelligibility": "较低，不同方言区基本无法互通",
                    "dialect_mention_frequency": np.mean([d["culture_aspects"]["dialect_mentions"] for d in south_data]) if south_data else 0
                }
            },
            "dialect_diversity_index": {
                "north": 0.3,
                "south": 0.8,
                "explanation": "南方方言种类繁多，差异显著；北方方言相对统一"
            },
            "social_media_usage": {
                "south_north_dialect_mention_ratio": np.mean([d["culture_aspects"]["dialect_mentions"] for d in south_data]) / np.mean([d["culture_aspects"]["dialect_mentions"] for d in north_data]) if north_data and south_data else 1,
                "key_findings": [
                    "南方社交媒体上方言讨论度显著高于北方",
                    "粤语、闽南语等南方方言在网络上有独立的文化社区",
                    "北方方言与普通话差异较小，讨论度相对较低"
                ]
            },
            "dialect_features": {
                "north": {
                    "pronunciation": "声调较少，平翘舌分明，儿化音普遍",
                    "vocabulary": "与普通话词汇高度一致",
                    "grammar": "基本与普通话一致"
                },
                "south": {
                    "pronunciation": "声调较多（粤语9个，闽南语8个），保留古音",
                    "vocabulary": "大量特有词汇，与普通话差异大",
                    "grammar": "语序、助词等与普通话有显著差异"
                }
            }
        }
        
        self.results["dialect_usage"] = result
        return result

    def analyze_daily_lifestyle(self) -> Dict[str, Any]:
        print("Analyzing daily lifestyle patterns...")
        
        south_life = [d for d in self.life_service_data if d["region"] == "south"]
        north_life = [d for d in self.life_service_data if d["region"] == "north"]
        
        result = {
            "analysis_type": "daily_lifestyle",
            "timestamp": datetime.now().isoformat(),
            "daily_routine": {
                "north": {
                    "wake_up_time": north_life[0]["lifestyle_patterns"]["daily_routine"]["wake_up_time"] if north_life else "",
                    "lunch_time": north_life[0]["lifestyle_patterns"]["daily_routine"]["lunch_time"] if north_life else "",
                    "dinner_time": north_life[0]["lifestyle_patterns"]["daily_routine"]["dinner_time"] if north_life else "",
                    "sleep_time": north_life[0]["lifestyle_patterns"]["daily_routine"]["sleep_time"] if north_life else ""
                },
                "south": {
                    "wake_up_time": south_life[0]["lifestyle_patterns"]["daily_routine"]["wake_up_time"] if south_life else "",
                    "lunch_time": south_life[0]["lifestyle_patterns"]["daily_routine"]["lunch_time"] if south_life else "",
                    "dinner_time": south_life[0]["lifestyle_patterns"]["daily_routine"]["dinner_time"] if south_life else "",
                    "sleep_time": south_life[0]["lifestyle_patterns"]["daily_routine"]["sleep_time"] if south_life else ""
                },
                "comparison": {
                    "time_difference": "南方整体作息比北方晚约30-60分钟",
                    "dinner_time_difference": "南方晚餐普遍在18:30之后，北方多在18:00之前",
                    "night_owl_ratio": "南方夜间活动更频繁，夜生活更丰富"
                }
            },
            "weekend_activities": {
                "north": {
                    "morning_activities": ["晨练", "市场买菜", "做家务"],
                    "afternoon_activities": ["逛街", "超市购物", "家庭聚餐"],
                    "evening_activities": ["看电视", "家庭聚会", "散步"],
                    "dining_out_frequency": np.mean([d["lifestyle_patterns"]["social_activities"]["dining_out_frequency"] for d in north_life]) if north_life else 0
                },
                "south": {
                    "morning_activities": ["早茶", "晨运", "市场买菜"],
                    "afternoon_activities": ["逛街", "下午茶", "公园"],
                    "evening_activities": ["聚餐", "看电影", "逛夜市"],
                    "dining_out_frequency": np.mean([d["lifestyle_patterns"]["social_activities"]["dining_out_frequency"] for d in south_life]) if south_life else 0
                },
                "key_differences": [
                    "早茶文化是南方周末早晨的特色活动",
                    "南方下午茶文化更为普及",
                    "南方夜市和夜生活更为丰富",
                    "南方外出就餐频率高于北方"
                ]
            },
            "healthcare_preferences": {
                "north": {
                    "traditional_chinese_medicine_ratio": np.mean([d["lifestyle_patterns"]["healthcare_preferences"]["traditional_chinese_medicine_ratio"] for d in north_life]) if north_life else 0,
                    "health_consciousness": np.mean([d["lifestyle_patterns"]["healthcare_preferences"]["health_consciousness"] for d in north_life]) if north_life else 0,
                    "preferred_health_activities": ["晨练", "广场舞", "太极拳"]
                },
                "south": {
                    "traditional_chinese_medicine_ratio": np.mean([d["lifestyle_patterns"]["healthcare_preferences"]["traditional_chinese_medicine_ratio"] for d in south_life]) if south_life else 0,
                    "health_consciousness": np.mean([d["lifestyle_patterns"]["healthcare_preferences"]["health_consciousness"] for d in south_life]) if south_life else 0,
                    "preferred_health_activities": ["煲汤养生", "凉茶", "早茶", "晨运"]
                },
                "comparison": {
                    "south_north_tcm_ratio": np.mean([d["lifestyle_patterns"]["healthcare_preferences"]["traditional_chinese_medicine_ratio"] for d in south_life]) / np.mean([d["lifestyle_patterns"]["healthcare_preferences"]["traditional_chinese_medicine_ratio"] for d in north_life]) if north_life and south_life else 1,
                    "key_findings": [
                        "南方对中医和养生的重视程度更高",
                        "煲汤、凉茶等养生方式是南方特色",
                        "北方更倾向于西医和现代医疗方式"
                    ]
                }
            }
        }
        
        self.results["daily_lifestyle"] = result
        return result

    def analyze_social_interaction(self) -> Dict[str, Any]:
        print("Analyzing social interaction patterns...")
        
        south_life = [d for d in self.life_service_data if d["region"] == "south"]
        north_life = [d for d in self.life_service_data if d["region"] == "north"]
        
        result = {
            "analysis_type": "social_interaction",
            "timestamp": datetime.now().isoformat(),
            "dining_culture": {
                "north": {
                    "dining_style": "大盘菜、分量足、讲究实在",
                    "drinking_culture": "酒文化浓厚，劝酒、敬酒仪式感强",
                    "payment_habit": "AA制较少，通常由一人买单",
                    "restaurant_types": ["东北菜馆", "川菜馆", "火锅店"]
                },
                "south": {
                    "dining_style": "精致小盘、讲究色香味形",
                    "drinking_culture": "相对清淡，茶酒并重",
                    "payment_habit": "AA制普遍，年轻人尤其流行",
                    "restaurant_types": ["粤菜馆", "火锅店", "茶餐厅"]
                },
                "comparison": {
                    "portion_size_difference": "北方菜量普遍大于南方",
                    "social_dining_importance": "南北方都重视聚餐，但形式不同",
                    "tea_culture": "南方早茶、下午茶文化是社交重要场所"
                }
            },
            "entertainment_preferences": {
                "north": {
                    "ktv_popularity": np.mean([d["lifestyle_patterns"]["social_activities"]["ktv_popularity"] for d in north_life]) if north_life else 0,
                    "tea_house_popularity": np.mean([d["lifestyle_patterns"]["social_activities"]["tea_house_popularity"] for d in north_life]) if north_life else 0,
                    "popular_activities": ["KTV", "洗浴中心", "棋牌室", "聚餐"]
                },
                "south": {
                    "ktv_popularity": np.mean([d["lifestyle_patterns"]["social_activities"]["ktv_popularity"] for d in south_life]) if south_life else 0,
                    "tea_house_popularity": np.mean([d["lifestyle_patterns"]["social_activities"]["tea_house_popularity"] for d in south_life]) if south_life else 0,
                    "popular_activities": ["早茶", "下午茶", "聚餐", "看电影", "逛夜市"]
                },
                "comparison": {
                    "south_north_tea_house_ratio": np.mean([d["lifestyle_patterns"]["social_activities"]["tea_house_popularity"] for d in south_life]) / np.mean([d["lifestyle_patterns"]["social_activities"]["tea_house_popularity"] for d in north_life]) if north_life and south_life else 1,
                    "key_findings": [
                        "南方茶馆/茶餐厅是重要社交场所，北方相对较少",
                        "南方夜生活更丰富，KTV和夜市都很流行",
                        "北方洗浴文化是特色社交场景"
                    ]
                }
            }
        }
        
        self.results["social_interaction"] = result
        return result

    def get_all_results(self) -> Dict[str, Any]:
        return self.results

    def save_results(self, filepath: str = None):
        if filepath is None:
            filepath = RESULTS_DIR / "culture_analysis_results.json"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        
        print(f"Culture analysis results saved to {filepath}")
