from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union
from enum import Enum
import math
from datetime import datetime, date
import logging
from pathlib import Path
import json

from twin.geo_fence import GeoLocation, RegionType, ClimateZone, GeoFenceEngine
from twin.fusion_profile import FusionProfile, UserPreferences
from twin.environment_model import (
    ClimateEnvironment, ClimateEnvironmentFactory,
    ComfortIndexEngine, DiscomfortIndex, ComfortLevel,
    Season
)
from twin.dynamic_energy import (
    DynamicEnergyProfileFactory, DynamicEnergyCalculator,
    DynamicEnergyModel,
    EnergyUsageProfile, HeatingType, CoolingType
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class FoodRecommendation:
    dish_name: str
    category: str
    adaptability_score: float
    reason: str
    ingredients: List[str] = field(default_factory=list)
    difficulty_level: int = 2
    taste_profile: Dict[str, float] = field(default_factory=dict)


@dataclass
class ComfortCurveData:
    comfort_index: float
    discomfort_score: float
    comfort_level: ComfortLevel
    
    temp_penalty: float
    humidity_penalty: float
    wind_penalty: float
    sunshine_penalty: float
    temp_variation_penalty: float
    
    primary_discomfort: str
    adaptation_tips: List[str] = field(default_factory=list)


@dataclass
class TransitionPainIndex:
    overall_pain_score: float
    
    temp_change_pain: float
    humidity_change_pain: float
    climate_shift_pain: float
    discomfort_score_diff: float
    
    pain_level: str
    estimated_adaptation_days: int
    key_challenges: List[str] = field(default_factory=list)
    adaptation_strategies: List[str] = field(default_factory=list)


@dataclass
class VirtualLifeScenario:
    scenario_id: str
    scenario_type: str
    title: str
    description: str
    
    source_location: GeoLocation
    target_location: GeoLocation
    
    source_environment: ClimateEnvironment
    target_environment: ClimateEnvironment
    
    source_comfort: ComfortCurveData
    target_comfort: ComfortCurveData
    
    transition_pain: TransitionPainIndex
    
    energy_impact: Dict[str, Any] = field(default_factory=dict)
    food_recommendations: List[FoodRecommendation] = field(default_factory=list)
    lifestyle_adaptations: List[Dict[str, Any]] = field(default_factory=list)
    cultural_tips: List[str] = field(default_factory=list)
    
    estimated_adaptation_days: int = 30
    difficulty_level: int = 3
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "scenario_type": self.scenario_type,
            "title": self.title,
            "description": self.description,
            "source_location": self.source_location.to_dict(),
            "target_location": self.target_location.to_dict(),
            "source_environment": self.source_environment.to_dict(),
            "target_environment": self.target_environment.to_dict(),
            "source_comfort": {
                "comfort_index": round(self.source_comfort.comfort_index, 3),
                "discomfort_score": round(self.source_comfort.discomfort_score, 3),
                "comfort_level": self.source_comfort.comfort_level.value,
                "penalties": {
                    "temperature": round(self.source_comfort.temp_penalty, 3),
                    "humidity": round(self.source_comfort.humidity_penalty, 3),
                    "wind": round(self.source_comfort.wind_penalty, 3),
                    "sunshine": round(self.source_comfort.sunshine_penalty, 3),
                    "temp_variation": round(self.source_comfort.temp_variation_penalty, 3)
                },
                "primary_discomfort": self.source_comfort.primary_discomfort,
                "adaptation_tips": self.source_comfort.adaptation_tips
            },
            "target_comfort": {
                "comfort_index": round(self.target_comfort.comfort_index, 3),
                "discomfort_score": round(self.target_comfort.discomfort_score, 3),
                "comfort_level": self.target_comfort.comfort_level.value,
                "penalties": {
                    "temperature": round(self.target_comfort.temp_penalty, 3),
                    "humidity": round(self.target_comfort.humidity_penalty, 3),
                    "wind": round(self.target_comfort.wind_penalty, 3),
                    "sunshine": round(self.target_comfort.sunshine_penalty, 3),
                    "temp_variation": round(self.target_comfort.temp_variation_penalty, 3)
                },
                "primary_discomfort": self.target_comfort.primary_discomfort,
                "adaptation_tips": self.target_comfort.adaptation_tips
            },
            "transition_pain": {
                "overall_pain_score": round(self.transition_pain.overall_pain_score, 3),
                "temp_change_pain": round(self.transition_pain.temp_change_pain, 3),
                "humidity_change_pain": round(self.transition_pain.humidity_change_pain, 3),
                "climate_shift_pain": round(self.transition_pain.climate_shift_pain, 3),
                "discomfort_score_diff": round(self.transition_pain.discomfort_score_diff, 3),
                "pain_level": self.transition_pain.pain_level,
                "key_challenges": self.transition_pain.key_challenges,
                "adaptation_strategies": self.transition_pain.adaptation_strategies
            },
            "energy_impact": self.energy_impact,
            "food_recommendations": [
                {
                    "dish_name": rec.dish_name,
                    "category": rec.category,
                    "adaptability_score": rec.adaptability_score,
                    "reason": rec.reason,
                    "ingredients": rec.ingredients,
                    "difficulty_level": rec.difficulty_level
                }
                for rec in self.food_recommendations
            ],
            "lifestyle_adaptations": self.lifestyle_adaptations,
            "cultural_tips": self.cultural_tips,
            "estimated_adaptation_days": self.estimated_adaptation_days,
            "difficulty_level": self.difficulty_level
        }


class RegionalEnergyBaseline:
    @classmethod
    def get_baseline(cls, region_type: RegionType) -> EnergyUsageProfile:
        if region_type == RegionType.NORTH:
            return cls._create_fallback_north_profile()
        elif region_type == RegionType.SOUTH:
            return cls._create_fallback_south_profile()
        else:
            return cls._create_fallback_border_profile()
    
    @classmethod
    def _create_fallback_north_profile(cls) -> EnergyUsageProfile:
        return EnergyUsageProfile(
            heating_days_per_year=120,
            heating_hours_per_day=16.0,
            heating_power_kw=2.5,
            cooling_days_per_year=60,
            cooling_hours_per_day=8.0,
            cooling_power_kw=1.5,
            heating_type=HeatingType.CENTRAL_HEATING,
            cooling_type=CoolingType.AIR_CONDITIONER,
            efficiency_factor=0.85
        )
    
    @classmethod
    def _create_fallback_south_profile(cls) -> EnergyUsageProfile:
        return EnergyUsageProfile(
            heating_days_per_year=30,
            heating_hours_per_day=4.0,
            heating_power_kw=1.5,
            cooling_days_per_year=150,
            cooling_hours_per_day=12.0,
            cooling_power_kw=2.0,
            heating_type=HeatingType.AIR_CONDITIONER,
            cooling_type=CoolingType.AIR_CONDITIONER,
            efficiency_factor=0.90
        )
    
    @classmethod
    def _create_fallback_border_profile(cls) -> EnergyUsageProfile:
        return EnergyUsageProfile(
            heating_days_per_year=75,
            heating_hours_per_day=10.0,
            heating_power_kw=2.0,
            cooling_days_per_year=100,
            cooling_hours_per_day=10.0,
            cooling_power_kw=1.75,
            heating_type=HeatingType.AIR_CONDITIONER,
            cooling_type=CoolingType.AIR_CONDITIONER,
            efficiency_factor=0.88
        )


class EnergyCalculator:
    @classmethod
    def calculate_heating_cost(cls, profile: EnergyUsageProfile, is_central_heating: bool = False) -> Dict[str, float]:
        return DynamicEnergyCalculator.calculate_heating_cost(profile, is_central_heating)
    
    @classmethod
    def calculate_cooling_cost(cls, profile: EnergyUsageProfile) -> Dict[str, float]:
        return DynamicEnergyCalculator.calculate_cooling_cost(profile)
    
    @classmethod
    def calculate_total_energy_cost(cls, profile: EnergyUsageProfile, is_central_heating: bool = False) -> Dict[str, Any]:
        return DynamicEnergyCalculator.calculate_total_energy_cost(profile, is_central_heating)
    
    @classmethod
    def compare_energy_costs(cls,
                              source_profile: EnergyUsageProfile,
                              target_profile: EnergyUsageProfile,
                              source_is_central_heating: bool = False,
                              target_is_central_heating: bool = False) -> Dict[str, Any]:
        return DynamicEnergyCalculator.compare_energy_costs(
            source_profile, target_profile,
            source_is_central_heating, target_is_central_heating
        )


class FoodRecommender:
    NORTH_FAVORITES = [
        FoodRecommendation(
            dish_name="饺子",
            category="主食",
            adaptability_score=0.85,
            reason="北方经典主食，适合冬季食用，馅料可根据口味调整",
            ingredients=["面粉", "猪肉", "白菜", "大葱", "生姜"],
            difficulty_level=3,
            taste_profile={"salty": 0.7, "umami": 0.8, "savory": 0.9}
        ),
        FoodRecommendation(
            dish_name="包子",
            category="主食",
            adaptability_score=0.80,
            reason="发面食品，馅料多样，适合早餐",
            ingredients=["面粉", "酵母", "猪肉", "蔬菜"],
            difficulty_level=2,
            taste_profile={"salty": 0.6, "soft": 0.9, "savory": 0.8}
        ),
        FoodRecommendation(
            dish_name="面条",
            category="主食",
            adaptability_score=0.90,
            reason="北方日常主食，种类繁多，可搭配不同卤汁",
            ingredients=["面粉", "水", "盐"],
            difficulty_level=2,
            taste_profile={"neutral": 0.9, "versatile": 1.0}
        ),
        FoodRecommendation(
            dish_name="锅包肉",
            category="肉类",
            adaptability_score=0.75,
            reason="东北名菜，外酥里嫩，酸甜口味适合南方人尝试",
            ingredients=["猪里脊肉", "淀粉", "番茄酱", "白糖", "白醋"],
            difficulty_level=3,
            taste_profile={"sweet": 0.6, "sour": 0.5, "crispy": 0.9}
        ),
        FoodRecommendation(
            dish_name="地三鲜",
            category="蔬菜",
            adaptability_score=0.85,
            reason="东北家常菜，茄子、土豆、青椒完美搭配",
            ingredients=["茄子", "土豆", "青椒", "大蒜", "酱油"],
            difficulty_level=2,
            taste_profile={"savory": 0.8, "soft": 0.7, "umami": 0.75}
        ),
    ]
    
    SOUTH_FAVORITES = [
        FoodRecommendation(
            dish_name="白切鸡",
            category="肉类",
            adaptability_score=0.85,
            reason="广东名菜，原汁原味，清淡健康",
            ingredients=["三黄鸡", "生姜", "葱", "沙姜", "生抽"],
            difficulty_level=2,
            taste_profile={"light": 0.9, "umami": 0.85, "tender": 0.9}
        ),
        FoodRecommendation(
            dish_name="清蒸鱼",
            category="海鲜",
            adaptability_score=0.90,
            reason="南方经典做法，保留鱼的鲜美",
            ingredients=["鲈鱼", "葱", "姜", "蒸鱼豉油", "料酒"],
            difficulty_level=2,
            taste_profile={"light": 0.9, "fresh": 0.95, "tender": 0.9}
        ),
        FoodRecommendation(
            dish_name="糖水",
            category="甜品",
            adaptability_score=0.95,
            reason="广东特色甜品，种类繁多，四季皆宜",
            ingredients=["红豆", "绿豆", "银耳", "莲子", "冰糖"],
            difficulty_level=1,
            taste_profile={"sweet": 0.8, "light": 0.9, "comforting": 0.9}
        ),
        FoodRecommendation(
            dish_name="肠粉",
            category="早餐",
            adaptability_score=0.80,
            reason="广东早餐经典，嫩滑可口",
            ingredients=["粘米粉", "澄粉", "水", "鸡蛋", "猪肉"],
            difficulty_level=3,
            taste_profile={"soft": 0.95, "light": 0.85, "savory": 0.7}
        ),
        FoodRecommendation(
            dish_name="烧腊",
            category="肉类",
            adaptability_score=0.75,
            reason="广东特色，色香味俱全",
            ingredients=["鸭肉", "猪肉", "叉烧酱", "蜂蜜", "五香粉"],
            difficulty_level=3,
            taste_profile={"sweet": 0.5, "savory": 0.85, "aromatic": 0.9}
        ),
    ]
    
    BRIDGE_FOODS = [
        FoodRecommendation(
            dish_name="麻辣香锅",
            category="融合",
            adaptability_score=0.85,
            reason="可自由调整辣度，食材选择多样",
            ingredients=["各种蔬菜", "肉类", "火锅底料", "干辣椒"],
            difficulty_level=2,
            taste_profile={"spicy": 0.7, "savory": 0.8, "versatile": 0.9}
        ),
        FoodRecommendation(
            dish_name="番茄炒蛋",
            category="家常菜",
            adaptability_score=0.95,
            reason="南北通吃，酸甜可口，简单易做",
            ingredients=["番茄", "鸡蛋", "葱", "盐", "糖"],
            difficulty_level=1,
            taste_profile={"sweet": 0.6, "sour": 0.4, "comforting": 0.9}
        ),
        FoodRecommendation(
            dish_name="红烧肉",
            category="肉类",
            adaptability_score=0.90,
            reason="经典家常菜，甜咸适中，南北都爱",
            ingredients=["五花肉", "冰糖", "酱油", "料酒", "八角"],
            difficulty_level=2,
            taste_profile={"sweet": 0.5, "savory": 0.8, "tender": 0.9}
        ),
        FoodRecommendation(
            dish_name="饺子（甜咸双拼）",
            category="融合",
            adaptability_score=0.80,
            reason="可同时准备甜咸两种馅料，满足不同口味",
            ingredients=["面粉", "猪肉", "白菜", "红豆", "白糖"],
            difficulty_level=3,
            taste_profile={"versatile": 1.0, "customizable": 0.95}
        ),
    ]
    
    @classmethod
    def recommend_for_transition(cls,
                                   source_region: RegionType,
                                   target_region: RegionType,
                                   preferences: Optional[UserPreferences] = None,
                                   limit: int = 10) -> Dict[str, List[FoodRecommendation]]:
        preferences = preferences or UserPreferences()
        
        recommendations = {
            "must_try": [],
            "adaptable": [],
            "bridge_foods": [],
            "tips": []
        }
        
        is_southerner_in_north = (source_region == RegionType.SOUTH and 
                                   target_region == RegionType.NORTH)
        is_northerner_in_south = (source_region == RegionType.NORTH and 
                                   target_region == RegionType.SOUTH)
        
        if is_southerner_in_north:
            recommendations["must_try"] = cls._get_sorted_recommendations(
                cls.NORTH_FAVORITES, preferences, limit
            )
            recommendations["tips"] = [
                "北方面食为主，可逐步适应馒头、面条等主食",
                "北方菜偏咸，可主动要求少放盐",
                "冬季干燥，多喝汤水补充水分",
                "东北菜量较大，建议多人分享"
            ]
        
        elif is_northerner_in_south:
            recommendations["must_try"] = cls._get_sorted_recommendations(
                cls.SOUTH_FAVORITES, preferences, limit
            )
            recommendations["tips"] = [
                "南方饮食偏清淡、偏甜，可逐步适应",
                "南方汤文化发达，饭前喝汤是好习惯",
                "早茶文化丰富，推荐体验虾饺、烧卖等点心",
                "南方天气炎热，糖水是很好的消暑选择"
            ]
        
        else:
            recommendations["must_try"] = cls._get_sorted_recommendations(
                cls.BRIDGE_FOODS + cls.NORTH_FAVORITES + cls.SOUTH_FAVORITES,
                preferences, limit
            )
        
        recommendations["bridge_foods"] = cls._get_sorted_recommendations(
            cls.BRIDGE_FOODS, preferences, min(5, limit)
        )
        
        recommendations["adaptable"] = cls._generate_adaptable_recipes(
            source_region, target_region, preferences
        )
        
        return recommendations
    
    @classmethod
    def _get_sorted_recommendations(cls,
                                      foods: List[FoodRecommendation],
                                      preferences: UserPreferences,
                                      limit: int) -> List[FoodRecommendation]:
        scored_foods = []
        for food in foods:
            score = food.adaptability_score
            
            if preferences.food_sweet_ratio > 0.6:
                score += food.taste_profile.get("sweet", 0) * 0.2
            elif preferences.food_salty_ratio > 0.6:
                score += food.taste_profile.get("salty", 0) * 0.2
            
            if preferences.food_spicy_ratio > 0.6:
                score += food.taste_profile.get("spicy", 0) * 0.15
            
            if preferences.food_light_ratio > 0.6:
                score += food.taste_profile.get("light", 0) * 0.2
            
            scored_foods.append((food, score))
        
        scored_foods.sort(key=lambda x: x[1], reverse=True)
        
        return [food for food, _ in scored_foods[:limit]]
    
    @classmethod
    def _generate_adaptable_recipes(cls,
                                      source_region: RegionType,
                                      target_region: RegionType,
                                      preferences: UserPreferences) -> List[Dict[str, Any]]:
        adaptable_recipes = []
        
        if source_region == RegionType.SOUTH and target_region == RegionType.NORTH:
            adaptable_recipes.extend([
                {
                    "title": "南方风味饺子馅",
                    "description": "用南方常用食材改良饺子馅，加入虾仁、香菇等",
                    "ingredients": ["猪肉", "虾仁", "香菇", "竹笋", "姜葱"],
                    "adaptation_tip": "可略微增加甜味，减少盐量"
                },
                {
                    "title": "粤式面条改良",
                    "description": "用竹升面做法，适应北方面条为主食的习惯",
                    "ingredients": ["高筋面粉", "鸭蛋", "碱水"],
                    "adaptation_tip": "可搭配南方风味的牛腩、云吞等浇头"
                }
            ])
        
        elif source_region == RegionType.NORTH and target_region == RegionType.SOUTH:
            adaptable_recipes.extend([
                {
                    "title": "北方风味早茶点",
                    "description": "用北方常用食材做粤式点心，如猪肉白菜馅虾饺",
                    "ingredients": ["澄粉", "玉米淀粉", "猪肉", "白菜"],
                    "adaptation_tip": "可增加馅料咸度，减少甜味"
                },
                {
                    "title": "改良版红烧肉",
                    "description": "增加甜度，适应南方口味",
                    "ingredients": ["五花肉", "冰糖", "花雕酒", "酱油"],
                    "adaptation_tip": "比北方做法多加冰糖，少加盐"
                }
            ])
        
        return adaptable_recipes


class ComfortCurveAnalyzer:
    COMFORT_SCORE_WEIGHTS = {
        "temperature": 0.35,
        "humidity": 0.25,
        "wind": 0.15,
        "sunshine": 0.15,
        "temp_variation": 0.10
    }
    
    @classmethod
    def analyze_comfort_curve(cls, env: ClimateEnvironment) -> ComfortCurveData:
        discomfort_index = ComfortIndexEngine.calculate_discomfort_index(env)
        
        comfort_index = 1.0 - discomfort_index.overall_score
        
        return ComfortCurveData(
            comfort_index=comfort_index,
            discomfort_score=discomfort_index.overall_score,
            comfort_level=discomfort_index.comfort_level,
            temp_penalty=discomfort_index.temperature_penalty,
            humidity_penalty=discomfort_index.humidity_penalty,
            wind_penalty=discomfort_index.wind_penalty,
            sunshine_penalty=discomfort_index.sunshine_penalty,
            temp_variation_penalty=discomfort_index.temp_variation_penalty,
            primary_discomfort=discomfort_index.primary_discomfort,
            adaptation_tips=discomfort_index.adaptation_tips
        )
    
    @classmethod
    def calculate_transition_pain(cls,
                                    source_env: ClimateEnvironment,
                                    target_env: ClimateEnvironment,
                                    source_comfort: ComfortCurveData,
                                    target_comfort: ComfortCurveData) -> TransitionPainIndex:
        temp_diff = abs(target_env.avg_temp - source_env.avg_temp)
        humidity_diff = abs(target_env.relative_humidity - source_env.relative_humidity)
        
        temp_change_pain = min(1.0, temp_diff / 20)
        humidity_change_pain = min(1.0, humidity_diff / 40)
        
        source_region = source_env.region_type
        target_region = target_env.region_type
        
        if source_region != target_region:
            if source_region == RegionType.SOUTH and target_region == RegionType.NORTH:
                climate_shift_pain = 0.6
            elif source_region == RegionType.NORTH and target_region == RegionType.SOUTH:
                    climate_shift_pain = 0.5
            else:
                climate_shift_pain = 0.3
        else:
            climate_shift_pain = 0.1
        
        discomfort_score_diff = target_comfort.discomfort_score - source_comfort.discomfort_score
        
        overall_pain_score = (
            temp_change_pain * 0.35 +
            humidity_change_pain * 0.25 +
            climate_shift_pain * 0.25 +
            max(0, discomfort_score_diff) * 0.15
        )
        
        overall_pain_score = min(1.0, overall_pain_score)
        
        if overall_pain_score <= 0.2:
            pain_level = "极低"
            estimated_days = 7
        elif overall_pain_score <= 0.4:
            pain_level = "低"
            estimated_days = 15
        elif overall_pain_score <= 0.6:
            pain_level = "中等"
            estimated_days = 30
        elif overall_pain_score <= 0.8:
            pain_level = "高"
            estimated_days = 45
        else:
            pain_level = "极高"
            estimated_days = 60
        
        key_challenges = cls._identify_key_challenges(
            source_env, target_env, source_comfort, target_comfort
        )
        
        adaptation_strategies = cls._generate_adaptation_strategies(
            source_env, target_env, source_comfort, target_comfort
        )
        
        return TransitionPainIndex(
            overall_pain_score=overall_pain_score,
            temp_change_pain=temp_change_pain,
            humidity_change_pain=humidity_change_pain,
            climate_shift_pain=climate_shift_pain,
            discomfort_score_diff=discomfort_score_diff,
            pain_level=pain_level,
            estimated_adaptation_days=estimated_days,
            key_challenges=key_challenges,
            adaptation_strategies=adaptation_strategies
        )
    
    @classmethod
    def _identify_key_challenges(cls,
                                 source_env: ClimateEnvironment,
                                 target_env: ClimateEnvironment,
                                 source_comfort: ComfortCurveData,
                                 target_comfort: ComfortCurveData) -> List[str]:
        challenges = []
        
        temp_diff = target_env.avg_temp - source_env.avg_temp
        humidity_diff = target_env.relative_humidity - source_env.relative_humidity
        
        if abs(temp_diff) > 10:
            if temp_diff > 0:
                challenges.append(f"气温大幅上升 {temp_diff:+.0f}℃，需要适应更热的天气")
            else:
                challenges.append(f"气温大幅下降 {temp_diff:+.0f}℃，需要适应更冷的天气")
        
        if abs(humidity_diff) > 20:
            if humidity_diff > 0:
                challenges.append(f"湿度增加 {humidity_diff:+.0f}%，需要适应更潮湿的环境")
            else:
                challenges.append(f"湿度减少 {abs(humidity_diff):.0f}%，需要适应更干燥的环境")
        
        if target_comfort.temp_penalty > 0.5:
            if target_env.avg_temp < 5:
                challenges.append("目标地区冬季寒冷，保暖是主要挑战")
            elif target_env.avg_temp > 30:
                challenges.append("目标地区夏季炎热，防暑是主要挑战")
        
        if target_comfort.humidity_penalty > 0.4:
            if target_env.relative_humidity > 70:
                challenges.append("目标地区空气潮湿，需要注意防霉除湿")
            elif target_env.relative_humidity < 35:
                challenges.append("目标地区空气干燥，需要注意保湿补水")
        
        return challenges
    
    @classmethod
    def _generate_adaptation_strategies(cls,
                                         source_env: ClimateEnvironment,
                                         target_env: ClimateEnvironment,
                                         source_comfort: ComfortCurveData,
                                         target_comfort: ComfortCurveData) -> List[str]:
        strategies = []
        
        temp_diff = target_env.avg_temp - source_env.avg_temp
        
        if temp_diff < -5:
            strategies.extend([
                "逐步增加户外活动时间，让身体适应低温",
                "准备多层次的保暖衣物：羽绒服、保暖内衣、围巾、手套",
                "室内使用加湿器，预防皮肤干燥和呼吸道问题"
            ])
        elif temp_diff > 5:
            strategies.extend([
                "避免中午时段外出，选择清晨或傍晚活动",
                "常备藿香正气水等防暑药品",
                "多喝水，注意补充电解质"
            ])
        
        humidity_diff = target_env.relative_humidity - source_env.relative_humidity
        
        if humidity_diff > 15:
            strategies.extend([
                "使用除湿机控制室内湿度",
                "注意衣物防霉，晴天及时晾晒",
                "饮食上多吃祛湿食物，如薏米、红豆"
            ])
        elif humidity_diff < -15:
            strategies.extend([
                "使用加湿器增加空气湿度",
                "多喝水，使用保湿护肤品",
                "室内摆放绿植，改善微气候"
            ])
        
        strategies.extend([
            "保持开放心态，文化差异是正常的，不必过于焦虑",
            "主动沟通，有疑问主动询问，大多数人都很乐意解释",
            "尝试新事物，美食、习俗、方言都是了解新文化的方式"
        ])
        
        return strategies


class VirtualLifeSimulator:
    def __init__(self, 
                 geo_engine: Optional[GeoFenceEngine] = None,
                 fusion_engine = None):
        self.geo_engine = geo_engine
        self.fusion_engine = fusion_engine
    
    def simulate_transition(self,
                             user_id: str,
                             source_city: str,
                             target_city: str,
                             preferences: Optional[UserPreferences] = None,
                             season: Optional[Season] = None,
                             date_obj: Optional[date] = None) -> VirtualLifeScenario:
        logger.info(f"Simulating life transition: {source_city} -> {target_city}")
        
        preferences = preferences or UserPreferences()
        
        if self.geo_engine:
            source_location = self.geo_engine.geocode(source_city)
            target_location = self.geo_engine.geocode(target_city)
        else:
            engine = GeoFenceEngine(use_geocoding=False)
            source_location = engine.geocode(source_city)
            target_location = engine.geocode(target_city)
        
        if not source_location:
            source_location = self._create_default_location(source_city, RegionType.NORTH)
        if not target_location:
            target_location = self._create_default_location(target_city, RegionType.SOUTH)
        
        source_env = ClimateEnvironmentFactory.create_from_location(
            source_location, season, date_obj
        )
        target_env = ClimateEnvironmentFactory.create_from_location(
            target_location, season, date_obj
        )
        
        source_comfort = ComfortCurveAnalyzer.analyze_comfort_curve(source_env)
        target_comfort = ComfortCurveAnalyzer.analyze_comfort_curve(target_env)
        
        transition_pain = ComfortCurveAnalyzer.calculate_transition_pain(
            source_env, target_env, source_comfort, target_comfort
        )
        
        energy_impact = self._calculate_energy_impact(
            source_location, target_location, source_env, target_env
        )
        
        food_recommendations = self._get_food_recommendations(
            source_location.region_type,
            target_location.region_type,
            preferences
        )
        
        lifestyle_adaptations = self._generate_lifestyle_adaptations(
            source_env, target_env, transition_pain
        )
        
        cultural_tips = self._generate_cultural_tips(
            source_location.region_type,
            target_location.region_type
        )
        
        difficulty_level = self._estimate_difficulty_from_pain(transition_pain)
        
        scenario_type = self._determine_scenario_type(
            source_location.region_type,
            target_location.region_type
        )
        
        scenario = VirtualLifeScenario(
            scenario_id=f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            scenario_type=scenario_type,
            title=self._generate_scenario_title(source_city, target_city, scenario_type),
            description=self._generate_scenario_description(source_city, target_city, scenario_type),
            source_location=source_location,
            target_location=target_location,
            source_environment=source_env,
            target_environment=target_env,
            source_comfort=source_comfort,
            target_comfort=target_comfort,
            transition_pain=transition_pain,
            energy_impact=energy_impact,
            food_recommendations=food_recommendations,
            lifestyle_adaptations=lifestyle_adaptations,
            cultural_tips=cultural_tips,
            estimated_adaptation_days=transition_pain.estimated_adaptation_days,
            difficulty_level=difficulty_level
        )
        
        return scenario
    
    def _calculate_energy_impact(self,
                                   source: GeoLocation,
                                   target: GeoLocation,
                                   source_env: ClimateEnvironment,
                                   target_env: ClimateEnvironment) -> Dict[str, Any]:
        source_profile = DynamicEnergyProfileFactory.create_from_environment(source_env)
        target_profile = DynamicEnergyProfileFactory.create_from_environment(target_env)
        
        source_is_central = source_env.region_type == RegionType.NORTH
        target_is_central = target_env.region_type == RegionType.NORTH
        
        comparison = DynamicEnergyCalculator.compare_energy_costs(
            source_profile, target_profile,
            source_is_central, target_is_central
        )
        
        return {
            "source_baseline": {
                "region": source_env.region_type.value,
                "heating_type": source_profile.heating_type.value,
                "heating_days": source_profile.heating_days_per_year,
                "cooling_days": source_profile.cooling_days_per_year,
                "avg_temp": source_env.avg_temp,
                "relative_humidity": source_env.relative_humidity
            },
            "target_baseline": {
                "region": target_env.region_type.value,
                "heating_type": target_profile.heating_type.value,
                "heating_days": target_profile.heating_days_per_year,
                "cooling_days": target_profile.cooling_days_per_year,
                "avg_temp": target_env.avg_temp,
                "relative_humidity": target_env.relative_humidity
            },
            "cost_comparison": comparison
        }
    
    def _get_food_recommendations(self,
                                    source_region: RegionType,
                                    target_region: RegionType,
                                    preferences: UserPreferences) -> List[FoodRecommendation]:
        recommendations = FoodRecommender.recommend_for_transition(
            source_region, target_region, preferences, limit=8
        )
        return recommendations.get("must_try", []) + recommendations.get("bridge_foods", [])
    
    def _generate_lifestyle_adaptations(self,
                                          source_env: ClimateEnvironment,
                                          target_env: ClimateEnvironment,
                                          transition_pain: TransitionPainIndex) -> List[Dict[str, Any]]:
        adaptations = []
        
        source_region = source_env.region_type
        target_region = target_env.region_type
        
        temp_diff = target_env.avg_temp - source_env.avg_temp
        humidity_diff = target_env.relative_humidity - source_env.relative_humidity
        
        if abs(temp_diff) > 5:
            if temp_diff > 0:
                adaptations.append({
                    "category": "气候适应",
                    "change": "气温上升",
                    "description": f"目标地区气温比原居住地高 {temp_diff:.1f}℃",
                    "impact": "high" if temp_diff > 10 else "medium"
                })
            else:
                adaptations.append({
                    "category": "气候适应",
                    "change": "气温下降",
                    "description": f"目标地区气温比原居住地低 {abs(temp_diff):.1f}℃",
                    "impact": "high" if abs(temp_diff) > 10 else "medium"
                })
        
        if abs(humidity_diff) > 10:
            if humidity_diff > 0:
                adaptations.append({
                    "category": "湿度适应",
                    "change": "湿度增加",
                    "description": f"目标地区湿度比原居住地高 {humidity_diff:.0f}%",
                    "impact": "medium"
                })
            else:
                adaptations.append({
                    "category": "湿度适应",
                    "change": "湿度下降",
                    "description": f"目标地区湿度比原居住地低 {abs(humidity_diff):.0f}%",
                    "impact": "medium"
                })
        
        if source_region == RegionType.SOUTH and target_region == RegionType.NORTH:
            adaptations.extend([
                {
                    "category": "作息",
                    "change": "作息时间提前",
                    "description": "北方作息普遍比南方早30-60分钟，注意调整生物钟",
                    "impact": "medium"
                },
                {
                    "category": "穿着",
                    "change": "冬季服装升级",
                    "description": "需要准备羽绒服、保暖内衣、雪地靴等厚重冬装",
                    "impact": "high"
                },
                {
                    "category": "护肤",
                    "change": "加强保湿",
                    "description": "北方冬季干燥，需要使用加湿器、保湿护肤品",
                    "impact": "medium"
                }
            ])
        
        elif source_region == RegionType.NORTH and target_region == RegionType.SOUTH:
            adaptations.extend([
                {
                    "category": "作息",
                    "change": "夜生活更丰富",
                    "description": "南方夜市、夜宵文化发达，作息时间可能延后",
                    "impact": "medium"
                },
                {
                    "category": "穿着",
                    "change": "轻薄外套为主",
                    "description": "冬季不需要厚重羽绒服，轻薄外套即可",
                    "impact": "medium"
                },
                {
                    "category": "居家",
                    "change": "注意防霉",
                    "description": "南方梅雨季节潮湿，需要除湿机、防霉用品",
                    "impact": "medium"
                },
                {
                    "category": "防暑",
                    "change": "应对漫长夏季",
                    "description": "夏季炎热漫长，空调使用率高，注意补充水分",
                    "impact": "high"
                }
            ])
        
        return adaptations
    
    def _generate_cultural_tips(self,
                                  source_region: RegionType,
                                  target_region: RegionType) -> List[str]:
        tips = []
        
        if source_region == RegionType.SOUTH and target_region == RegionType.NORTH:
            tips.extend([
                "北方酒文化浓厚，聚餐时劝酒习俗较多",
                "北方人性格豪爽，说话直接，不必过于敏感",
                "小年是腊月二十三，不是二十四",
                "饺子是春节、冬至等节日的重要食物",
                "公共澡堂文化在北方很常见，可以体验一下"
            ])
        
        elif source_region == RegionType.NORTH and target_region == RegionType.SOUTH:
            tips.extend([
                "早茶文化发达，周末喝早茶是重要社交活动",
                "汤文化重要，饭前喝汤是好习惯",
                "小年是腊月二十四，不是二十三",
                "汤圆是春节、冬至等节日的重要食物",
                "AA制在年轻人中很普遍，不必抢着买单",
                "方言差异大，建议使用普通话沟通"
            ])
        
        return tips
    
    def _estimate_difficulty_from_pain(self, transition_pain: TransitionPainIndex) -> int:
        pain_score = transition_pain.overall_pain_score
        
        if pain_score <= 0.2:
            return 1
        elif pain_score <= 0.4:
            return 2
        elif pain_score <= 0.6:
            return 3
        elif pain_score <= 0.8:
            return 4
        else:
            return 5
    
    def _determine_scenario_type(self,
                                   source_region: RegionType,
                                   target_region: RegionType) -> str:
        if source_region == RegionType.SOUTH and target_region == RegionType.NORTH:
            return "southerner_in_north"
        elif source_region == RegionType.NORTH and target_region == RegionType.SOUTH:
            return "northerner_in_south"
        elif source_region == target_region:
            return "same_region"
        else:
            return "cross_region"
    
    def _generate_scenario_title(self,
                                   source_city: str,
                                   target_city: str,
                                   scenario_type: str) -> str:
        titles = {
            "southerner_in_north": f"南方人在北方：{source_city} → {target_city} 生活模拟",
            "northerner_in_south": f"北方人在南方：{source_city} → {target_city} 生活模拟",
            "same_region": f"同区域生活：{source_city} → {target_city}",
            "cross_region": f"跨区域生活：{source_city} → {target_city}"
        }
        return titles.get(scenario_type, f"生活模拟：{source_city} → {target_city}")
    
    def _generate_scenario_description(self,
                                         source_city: str,
                                         target_city: str,
                                         scenario_type: str) -> str:
        descriptions = {
            "southerner_in_north": 
                f"模拟从南方城市 {source_city} 搬迁到北方城市 {target_city} 的生活场景。"
                f"系统将基于动态气候模型计算电费变化，分析舒适度曲线与适应痛苦指数，"
                f"并提供个性化的饮食推荐和文化适应建议。",
            "northerner_in_south":
                f"模拟从北方城市 {source_city} 搬迁到南方城市 {target_city} 的生活场景。"
                f"系统将基于动态气候模型计算电费变化，分析舒适度曲线与适应痛苦指数，"
                f"并提供个性化的饮食推荐和文化适应建议。",
            "same_region":
                f"模拟在同一文化区域内从 {source_city} 搬迁到 {target_city} 的生活场景。"
                f"由于文化相似性，适应难度较低。",
            "cross_region":
                f"模拟跨区域从 {source_city} 搬迁到 {target_city} 的生活场景。"
                f"体验不同地域文化的碰撞与融合。"
        }
        return descriptions.get(scenario_type, f"模拟从 {source_city} 到 {target_city} 的生活场景")
    
    def _create_default_location(self, city_name: str, default_region: RegionType) -> GeoLocation:
        from twin.geo_fence import GeoLocation, GeoCoordinate, ClimateZone
        
        default_coords = {
            "北京": GeoCoordinate(39.9042, 116.4074),
            "上海": GeoCoordinate(31.2304, 121.4737),
            "广州": GeoCoordinate(23.1291, 113.2644),
            "深圳": GeoCoordinate(22.5431, 114.0579),
        }
        
        coord = default_coords.get(city_name)
        if not coord:
            if default_region == RegionType.NORTH:
                coord = GeoCoordinate(39.9042, 116.4074)
            else:
                coord = GeoCoordinate(31.2304, 121.4737)
        
        return GeoLocation(
            coordinate=coord,
            address=f"{city_name}, 中国",
            city=city_name,
            province="",
            region_type=default_region,
            climate_zone=ClimateZone.TEMPERATURE if default_region == RegionType.NORTH else ClimateZone.SUBTROPICAL
        )
