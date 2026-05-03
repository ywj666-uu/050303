from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union
from enum import Enum
import logging
from pathlib import Path
import json
from datetime import datetime, timedelta
from abc import ABC, abstractmethod

from twin.geo_fence import GeoLocation, RegionType, ClimateZone
from twin.fusion_profile import FusionProfile, UserPreferences

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HeatingType(Enum):
    CENTRAL_HEATING = "central_heating"
    AIR_CONDITIONER = "air_conditioner"
    ELECTRIC_HEATER = "electric_heater"
    GAS_HEATER = "gas_heater"
    UNDERFLOOR_HEATING = "underfloor_heating"


class CoolingType(Enum):
    AIR_CONDITIONER = "air_conditioner"
    FAN = "fan"
    EVAPORATIVE_COOLER = "evaporative_cooler"


@dataclass
class EnergyUsageProfile:
    heating_days_per_year: int
    heating_hours_per_day: float
    heating_power_kw: float
    
    cooling_days_per_year: int
    cooling_hours_per_day: float
    cooling_power_kw: float
    
    electricity_price_per_kwh: float = 0.6
    gas_price_per_cubic_meter: float = 2.5
    
    heating_type: HeatingType = HeatingType.AIR_CONDITIONER
    cooling_type: CoolingType = CoolingType.AIR_CONDITIONER
    
    efficiency_factor: float = 1.0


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
class VirtualLifeScenario:
    scenario_id: str
    scenario_type: str
    title: str
    description: str
    
    source_location: GeoLocation
    target_location: GeoLocation
    
    energy_impact: Dict[str, Any] = field(default_factory=dict)
    food_recommendations: List[FoodRecommendation] = field(default_factory=list)
    lifestyle_adaptations: List[Dict[str, Any]] = field(default_factory=list)
    cultural_tips: List[str] = field(default_factory=list)
    
    estimated_adaptation_days: int = 30
    difficulty_level: int = 3


class RegionalEnergyBaseline:
    NORTH_BASELINE = EnergyUsageProfile(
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
    
    SOUTH_BASELINE = EnergyUsageProfile(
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
    def get_baseline(cls, region_type: RegionType) -> EnergyUsageProfile:
        if region_type == RegionType.NORTH:
            return cls.NORTH_BASELINE
        elif region_type == RegionType.SOUTH:
            return cls.SOUTH_BASELINE
        else:
            return EnergyUsageProfile(
                heating_days_per_year=75,
                heating_hours_per_day=10.0,
                heating_power_kw=2.0,
                cooling_days_per_year=100,
                cooling_hours_per_day=10.0,
                cooling_power_kw=1.75,
                heating_type=HeatingType.AIR_CONDITIONER,
                cooling_type=CoolingType.AIR_CONDITIONER
            )


class EnergyCalculator:
    CENTRAL_HEATING_COST_PER_SQUARE_METER = 25.0
    AVG_APARTMENT_SIZE = 80
    
    @classmethod
    def calculate_heating_cost(cls, profile: EnergyUsageProfile, is_central_heating: bool = False) -> Dict[str, float]:
        if is_central_heating:
            return {
                "annual_cost": cls.CENTRAL_HEATING_COST_PER_SQUARE_METER * cls.AVG_APARTMENT_SIZE,
                "monthly_avg": (cls.CENTRAL_HEATING_COST_PER_SQUARE_METER * cls.AVG_APARTMENT_SIZE) / 4,
                "per_day": 0,
                "cost_type": "central_heating"
            }
        
        heating_kwh = (
            profile.heating_days_per_year *
            profile.heating_hours_per_day *
            profile.heating_power_kw /
            profile.efficiency_factor
        )
        
        annual_cost = heating_kwh * profile.electricity_price_per_kwh
        
        return {
            "annual_cost": round(annual_cost, 2),
            "monthly_avg": round(annual_cost / 12, 2),
            "per_day": round(annual_cost / 365, 2),
            "heating_kwh_total": round(heating_kwh, 2),
            "cost_type": "electric"
        }
    
    @classmethod
    def calculate_cooling_cost(cls, profile: EnergyUsageProfile) -> Dict[str, float]:
        cooling_kwh = (
            profile.cooling_days_per_year *
            profile.cooling_hours_per_day *
            profile.cooling_power_kw /
            profile.efficiency_factor
        )
        
        annual_cost = cooling_kwh * profile.electricity_price_per_kwh
        
        return {
            "annual_cost": round(annual_cost, 2),
            "monthly_avg": round(annual_cost / 12, 2),
            "per_day": round(annual_cost / 365, 2),
            "cooling_kwh_total": round(cooling_kwh, 2)
        }
    
    @classmethod
    def calculate_total_energy_cost(cls, profile: EnergyUsageProfile, is_central_heating: bool = False) -> Dict[str, Any]:
        heating = cls.calculate_heating_cost(profile, is_central_heating)
        cooling = cls.calculate_cooling_cost(profile)
        
        return {
            "heating": heating,
            "cooling": cooling,
            "total_annual": round(heating["annual_cost"] + cooling["annual_cost"], 2),
            "total_monthly": round((heating["annual_cost"] + cooling["annual_cost"]) / 12, 2),
            "profile_details": {
                "heating_type": profile.heating_type.value,
                "cooling_type": profile.cooling_type.value,
                "heating_days": profile.heating_days_per_year,
                "cooling_days": profile.cooling_days_per_year,
                "electricity_price": profile.electricity_price_per_kwh
            }
        }
    
    @classmethod
    def compare_energy_costs(cls, 
                              source_profile: EnergyUsageProfile,
                              target_profile: EnergyUsageProfile,
                              source_is_central_heating: bool = False,
                              target_is_central_heating: bool = False) -> Dict[str, Any]:
        source_cost = cls.calculate_total_energy_cost(source_profile, source_is_central_heating)
        target_cost = cls.calculate_total_energy_cost(target_profile, target_is_central_heating)
        
        annual_diff = target_cost["total_annual"] - source_cost["total_annual"]
        monthly_diff = target_cost["total_monthly"] - source_cost["total_monthly"]
        
        percentage_change = (annual_diff / source_cost["total_annual"]) * 100 if source_cost["total_annual"] > 0 else 0
        
        return {
            "source": source_cost,
            "target": target_cost,
            "comparison": {
                "annual_difference": round(annual_diff, 2),
                "monthly_difference": round(monthly_diff, 2),
                "percentage_change": round(percentage_change, 1),
                "is_increase": annual_diff > 0,
                "change_description": cls._generate_change_description(
                    annual_diff, percentage_change, "energy"
                )
            },
            "insights": cls._generate_energy_insights(
                source_profile, target_profile, source_is_central_heating, target_is_central_heating
            )
        }
    
    @classmethod
    def _generate_change_description(cls, 
                                       absolute_diff: float, 
                                       percentage_diff: float,
                                       category: str) -> str:
        if absolute_diff == 0:
            return f"{category}费用基本不变"
        
        direction = "增加" if absolute_diff > 0 else "减少"
        abs_amount = abs(absolute_diff)
        abs_percent = abs(percentage_diff)
        
        return f"{category}费用{direction}约 ¥{abs_amount:,.0f}/年 ({abs_percent:.1f}%)"
    
    @classmethod
    def _generate_energy_insights(cls,
                                    source_profile: EnergyUsageProfile,
                                    target_profile: EnergyUsageProfile,
                                    source_central: bool,
                                    target_central: bool) -> List[Dict[str, str]]:
        insights = []
        
        if source_central and not target_central:
            insights.append({
                "type": "warning",
                "title": "取暖方式变化",
                "message": "从集中供暖转为空调/电暖器取暖，需注意电费支出增加"
            })
        elif not source_central and target_central:
            insights.append({
                "type": "info",
                "title": "取暖方式优化",
                "message": "转为集中供暖，取暖费用可能更加稳定且经济"
            })
        
        heating_day_diff = target_profile.heating_days_per_year - source_profile.heating_days_per_year
        if heating_day_diff > 30:
            insights.append({
                "type": "warning",
                "title": "冬季更长",
                "message": f"目标地区供暖天数比原居住地多 {heating_day_diff} 天，需准备更多保暖衣物"
            })
        elif heating_day_diff < -30:
            insights.append({
                "type": "info",
                "title": "冬季更短",
                "message": f"目标地区供暖天数比原居住地少 {abs(heating_day_diff)} 天，冬季更温暖"
            })
        
        cooling_day_diff = target_profile.cooling_days_per_year - source_profile.cooling_days_per_year
        if cooling_day_diff > 30:
            insights.append({
                "type": "warning",
                "title": "夏季更长更热",
                "message": f"目标地区制冷天数比原居住地多 {cooling_day_diff} 天，注意防暑降温"
            })
        
        return insights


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


class VirtualLifeSimulator:
    def __init__(self, 
                 geo_engine=None,
                 fusion_engine=None):
        self.geo_engine = geo_engine
        self.fusion_engine = fusion_engine
    
    def simulate_transition(self,
                             user_id: str,
                             source_city: str,
                             target_city: str,
                             preferences: Optional[UserPreferences] = None) -> VirtualLifeScenario:
        logger.info(f"Simulating life transition: {source_city} -> {target_city}")
        
        preferences = preferences or UserPreferences()
        
        if self.geo_engine:
            source_location = self.geo_engine.geocode(source_city)
            target_location = self.geo_engine.geocode(target_city)
        else:
            from twin.geo_fence import GeoFenceEngine, GeoLocation, GeoCoordinate
            engine = GeoFenceEngine(use_geocoding=False)
            source_location = engine.geocode(source_city)
            target_location = engine.geocode(target_city)
        
        if not source_location:
            source_location = self._create_default_location(source_city, RegionType.NORTH)
        if not target_location:
            target_location = self._create_default_location(target_city, RegionType.SOUTH)
        
        energy_impact = self._calculate_energy_impact(source_location, target_location)
        
        food_recommendations = self._get_food_recommendations(
            source_location.region_type,
            target_location.region_type,
            preferences
        )
        
        lifestyle_adaptations = self._generate_lifestyle_adaptations(
            source_location, target_location
        )
        
        cultural_tips = self._generate_cultural_tips(
            source_location.region_type,
            target_location.region_type
        )
        
        difficulty_level = self._estimate_difficulty(
            source_location, target_location, energy_impact
        )
        
        estimated_days = self._estimate_adaptation_days(
            source_location, target_location, difficulty_level
        )
        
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
            energy_impact=energy_impact,
            food_recommendations=food_recommendations,
            lifestyle_adaptations=lifestyle_adaptations,
            cultural_tips=cultural_tips,
            estimated_adaptation_days=estimated_days,
            difficulty_level=difficulty_level
        )
        
        return scenario
    
    def _calculate_energy_impact(self,
                                   source: GeoLocation,
                                   target: GeoLocation) -> Dict[str, Any]:
        source_baseline = RegionalEnergyBaseline.get_baseline(source.region_type)
        target_baseline = RegionalEnergyBaseline.get_baseline(target.region_type)
        
        source_is_central = source.region_type == RegionType.NORTH
        target_is_central = target.region_type == RegionType.NORTH
        
        comparison = EnergyCalculator.compare_energy_costs(
            source_baseline, target_baseline,
            source_is_central, target_is_central
        )
        
        return {
            "source_baseline": {
                "region": source.region_type.value,
                "heating_type": source_baseline.heating_type.value,
                "heating_days": source_baseline.heating_days_per_year,
                "cooling_days": source_baseline.cooling_days_per_year
            },
            "target_baseline": {
                "region": target.region_type.value,
                "heating_type": target_baseline.heating_type.value,
                "heating_days": target_baseline.heating_days_per_year,
                "cooling_days": target_baseline.cooling_days_per_year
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
                                          source: GeoLocation,
                                          target: GeoLocation) -> List[Dict[str, Any]]:
        adaptations = []
        
        source_region = source.region_type
        target_region = target.region_type
        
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
                },
                {
                    "category": "出行",
                    "change": "冬季出行方式变化",
                    "description": "冬季寒冷，网约车使用率增加，共享单车减少",
                    "impact": "low"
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
    
    def _estimate_difficulty(self,
                              source: GeoLocation,
                              target: GeoLocation,
                              energy_impact: Dict[str, Any]) -> int:
        score = 0
        
        if source.region_type != target.region_type:
            score += 3
        
        lat_diff = abs(source.coordinate.lat - target.coordinate.lat)
        if lat_diff > 10:
            score += 2
        elif lat_diff > 5:
            score += 1
        
        cost_change = energy_impact.get("cost_comparison", {}).get("comparison", {})
        percent_change = abs(cost_change.get("percentage_change", 0))
        if percent_change > 50:
            score += 2
        elif percent_change > 20:
            score += 1
        
        return max(1, min(5, score))
    
    def _estimate_adaptation_days(self,
                                    source: GeoLocation,
                                    target: GeoLocation,
                                    difficulty_level: int) -> int:
        base_days = {
            1: 7,
            2: 14,
            3: 30,
            4: 45,
            5: 60
        }
        
        return base_days.get(difficulty_level, 30)
    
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
                f"系统将计算电费变化、推荐适配的饮食清单，并提供文化适应建议。",
            "northerner_in_south":
                f"模拟从北方城市 {source_city} 搬迁到南方城市 {target_city} 的生活场景。"
                f"系统将计算电费变化、推荐适配的饮食清单，并提供文化适应建议。",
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
