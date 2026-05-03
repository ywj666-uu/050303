from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union
from enum import Enum
import logging
from pathlib import Path
import json
from datetime import datetime

from twin.geo_fence import (
    GeoLocation, GeoFenceEngine, 
    RegionType, ClimateZone
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FusionLevel(Enum):
    PURE_SOUTH = "pure_south"
    SOUTH_LEANING = "south_leaning"
    BALANCED = "balanced"
    NORTH_LEANING = "north_leaning"
    PURE_NORTH = "pure_north"


@dataclass
class UserPreferences:
    food_sweet_ratio: float = 0.5
    food_salty_ratio: float = 0.5
    food_spicy_ratio: float = 0.5
    food_light_ratio: float = 0.5
    
    heating_preference: str = "auto"
    cooling_preference: str = "auto"
    
    dialect_usage_frequency: float = 0.3
    
    custom_preferences: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, float]:
        return {
            "food_sweet_ratio": self.food_sweet_ratio,
            "food_salty_ratio": self.food_salty_ratio,
            "food_spicy_ratio": self.food_spicy_ratio,
            "food_light_ratio": self.food_light_ratio,
            "dialect_usage_frequency": self.dialect_usage_frequency,
            **self.custom_preferences
        }


@dataclass
class FusionProfile:
    user_id: str
    timestamp: str
    
    home_location: GeoLocation
    current_location: GeoLocation
    
    fusion_score: float
    fusion_level: FusionLevel
    
    dimension_scores: Dict[str, float] = field(default_factory=dict)
    recommendations: List[Dict[str, Any]] = field(default_factory=list)
    cultural_distance: Dict[str, float] = field(default_factory=dict)
    
    raw_data: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "timestamp": self.timestamp,
            "home_location": self.home_location.to_dict() if self.home_location else None,
            "current_location": self.current_location.to_dict() if self.current_location else None,
            "fusion_score": self.fusion_score,
            "fusion_level": self.fusion_level.value,
            "dimension_scores": self.dimension_scores,
            "recommendations": self.recommendations,
            "cultural_distance": self.cultural_distance,
            "raw_data": self.raw_data
        }
    
    @property
    def fusion_percentage(self) -> float:
        return round(self.fusion_score * 100, 1)
    
    @property
    def is_northerner_in_south(self) -> bool:
        return (self.home_location and self.home_location.is_north and 
                self.current_location and self.current_location.is_south)
    
    @property
    def is_southerner_in_north(self) -> bool:
        return (self.home_location and self.home_location.is_south and 
                self.current_location and self.current_location.is_north)


class FusionDimension(Enum):
    FOOD = "food"
    CLIMATE = "climate"
    LANGUAGE = "language"
    LIFESTYLE = "lifestyle"
    SOCIAL = "social"


class FusionProfileEngine:
    DIMENSION_WEIGHTS: Dict[FusionDimension, float] = {
        FusionDimension.FOOD: 0.30,
        FusionDimension.CLIMATE: 0.25,
        FusionDimension.LANGUAGE: 0.20,
        FusionDimension.LIFESTYLE: 0.15,
        FusionDimension.SOCIAL: 0.10,
    }
    
    REGION_BASELINE: Dict[RegionType, Dict[FusionDimension, float]] = {
        RegionType.SOUTH: {
            FusionDimension.FOOD: 0.85,
            FusionDimension.CLIMATE: 0.80,
            FusionDimension.LANGUAGE: 0.75,
            FusionDimension.LIFESTYLE: 0.85,
            FusionDimension.SOCIAL: 0.80,
        },
        RegionType.NORTH: {
            FusionDimension.FOOD: 0.20,
            FusionDimension.CLIMATE: 0.15,
            FusionDimension.LANGUAGE: 0.30,
            FusionDimension.LIFESTYLE: 0.20,
            FusionDimension.SOCIAL: 0.25,
        },
        RegionType.BORDER: {
            FusionDimension.FOOD: 0.50,
            FusionDimension.CLIMATE: 0.50,
            FusionDimension.LANGUAGE: 0.50,
            FusionDimension.LIFESTYLE: 0.50,
            FusionDimension.SOCIAL: 0.50,
        },
        RegionType.UNKNOWN: {
            FusionDimension.FOOD: 0.50,
            FusionDimension.CLIMATE: 0.50,
            FusionDimension.LANGUAGE: 0.50,
            FusionDimension.LIFESTYLE: 0.50,
            FusionDimension.SOCIAL: 0.50,
        },
    }
    
    def __init__(self, geo_engine: Optional[GeoFenceEngine] = None):
        self.geo_engine = geo_engine or GeoFenceEngine(use_geocoding=False)
        self._profile_cache: Dict[str, FusionProfile] = {}
    
    def generate_profile(self,
                         user_id: str,
                         home_city: Optional[str] = None,
                         current_city: Optional[str] = None,
                         home_location: Optional[GeoLocation] = None,
                         current_location: Optional[GeoLocation] = None,
                         preferences: Optional[UserPreferences] = None) -> FusionProfile:
        logger.info(f"Generating fusion profile for user: {user_id}")
        
        preferences = preferences or UserPreferences()
        
        if home_location is None and home_city:
            home_location = self.geo_engine.geocode(home_city)
            if not home_location:
                logger.warning(f"Could not geocode home city: {home_city}")
        
        if current_location is None and current_city:
            current_location = self.geo_engine.geocode(current_city)
            if not current_location:
                logger.warning(f"Could not geocode current city: {current_city}")
        
        if home_location is None:
            home_location = self._create_default_location(RegionType.NORTH)
        
        if current_location is None:
            current_location = home_location
        
        dimension_scores = self._calculate_dimension_scores(
            home_location, current_location, preferences
        )
        
        fusion_score = self._calculate_weighted_fusion(dimension_scores)
        
        fusion_level = self._determine_fusion_level(fusion_score)
        
        cultural_distance = self._calculate_cultural_distance(
            home_location, current_location
        )
        
        recommendations = self._generate_recommendations(
            home_location, current_location, fusion_score, dimension_scores
        )
        
        profile = FusionProfile(
            user_id=user_id,
            timestamp=datetime.now().isoformat(),
            home_location=home_location,
            current_location=current_location,
            fusion_score=fusion_score,
            fusion_level=fusion_level,
            dimension_scores={k.value: v for k, v in dimension_scores.items()},
            recommendations=recommendations,
            cultural_distance=cultural_distance,
            raw_data={
                "preferences": preferences.to_dict(),
                "dimension_weights": {k.value: v for k, v in self.DIMENSION_WEIGHTS.items()}
            }
        )
        
        self._profile_cache[user_id] = profile
        self._save_profile_to_file(profile)
        
        logger.info(f"Profile generated: fusion_score={fusion_score:.3f}, level={fusion_level.value}")
        return profile
    
    def _calculate_dimension_scores(self,
                                     home: GeoLocation,
                                     current: GeoLocation,
                                     preferences: UserPreferences) -> Dict[FusionDimension, float]:
        scores = {}
        
        scores[FusionDimension.FOOD] = self._calculate_food_score(
            home, current, preferences
        )
        
        scores[FusionDimension.CLIMATE] = self._calculate_climate_score(
            home, current
        )
        
        scores[FusionDimension.LANGUAGE] = self._calculate_language_score(
            home, current, preferences
        )
        
        scores[FusionDimension.LIFESTYLE] = self._calculate_lifestyle_score(
            home, current
        )
        
        scores[FusionDimension.SOCIAL] = self._calculate_social_score(
            home, current
        )
        
        return scores
    
    def _calculate_food_score(self,
                               home: GeoLocation,
                               current: GeoLocation,
                               preferences: UserPreferences) -> float:
        home_baseline = self.REGION_BASELINE[home.region_type][FusionDimension.FOOD]
        current_baseline = self.REGION_BASELINE[current.region_type][FusionDimension.FOOD]
        
        user_sweet = preferences.food_sweet_ratio
        user_salty = preferences.food_salty_ratio
        user_spicy = preferences.food_spicy_ratio
        user_light = preferences.food_light_ratio
        
        preference_score = (
            user_sweet * 0.85 +
            user_salty * 0.20 +
            user_spicy * 0.55 +
            user_light * 0.75
        ) / 4
        
        if home.region_type == current.region_type:
            location_factor = 0.5
        else:
            location_factor = abs(home_baseline - current_baseline)
        
        final_score = preference_score * 0.7 + location_factor * 0.3
        
        return max(0.0, min(1.0, final_score))
    
    def _calculate_climate_score(self,
                                  home: GeoLocation,
                                  current: GeoLocation) -> float:
        home_baseline = self.REGION_BASELINE[home.region_type][FusionDimension.CLIMATE]
        current_baseline = self.REGION_BASELINE[current.region_type][FusionDimension.CLIMATE]
        
        lat_diff = abs(home.coordinate.lat - current.coordinate.lat)
        climate_factor = min(lat_diff / 20.0, 1.0)
        
        if home.climate_zone == current.climate_zone:
            zone_factor = 0.0
        else:
            zone_factor = 0.3
        
        baseline_diff = abs(home_baseline - current_baseline)
        
        final_score = (
            baseline_diff * 0.5 +
            climate_factor * 0.3 +
            zone_factor * 0.2
        )
        
        return max(0.0, min(1.0, final_score))
    
    def _calculate_language_score(self,
                                   home: GeoLocation,
                                   current: GeoLocation,
                                   preferences: UserPreferences) -> float:
        home_baseline = self.REGION_BASELINE[home.region_type][FusionDimension.LANGUAGE]
        current_baseline = self.REGION_BASELINE[current.region_type][FusionDimension.LANGUAGE]
        
        dialect_factor = preferences.dialect_usage_frequency
        
        baseline_diff = abs(home_baseline - current_baseline)
        
        if home.region_type == current.region_type:
            region_factor = 0.2
        else:
            region_factor = 0.6
        
        final_score = (
            baseline_diff * 0.4 +
            dialect_factor * 0.3 +
            region_factor * 0.3
        )
        
        return max(0.0, min(1.0, final_score))
    
    def _calculate_lifestyle_score(self,
                                    home: GeoLocation,
                                    current: GeoLocation) -> float:
        home_baseline = self.REGION_BASELINE[home.region_type][FusionDimension.LIFESTYLE]
        current_baseline = self.REGION_BASELINE[current.region_type][FusionDimension.LIFESTYLE]
        
        baseline_diff = abs(home_baseline - current_baseline)
        
        home_city = home.city if hasattr(home, 'city') else ""
        current_city = current.city if hasattr(current, 'city') else ""
        
        if self._is_same_culture_circle(home_city, current_city):
            circle_factor = 0.1
        else:
            circle_factor = 0.4
        
        final_score = baseline_diff * 0.6 + circle_factor * 0.4
        
        return max(0.0, min(1.0, final_score))
    
    def _calculate_social_score(self,
                                 home: GeoLocation,
                                 current: GeoLocation) -> float:
        home_baseline = self.REGION_BASELINE[home.region_type][FusionDimension.SOCIAL]
        current_baseline = self.REGION_BASELINE[current.region_type][FusionDimension.SOCIAL]
        
        baseline_diff = abs(home_baseline - current_baseline)
        
        if home.region_type == current.region_type:
            social_factor = 0.2
        else:
            social_factor = 0.5
        
        final_score = baseline_diff * 0.5 + social_factor * 0.5
        
        return max(0.0, min(1.0, final_score))
    
    def _calculate_weighted_fusion(self,
                                    dimension_scores: Dict[FusionDimension, float]) -> float:
        total_score = 0.0
        total_weight = 0.0
        
        for dimension, score in dimension_scores.items():
            weight = self.DIMENSION_WEIGHTS.get(dimension, 0.2)
            total_score += score * weight
            total_weight += weight
        
        if total_weight > 0:
            return total_score / total_weight
        
        return 0.5
    
    def _determine_fusion_level(self, fusion_score: float) -> FusionLevel:
        if fusion_score <= 0.15:
            return FusionLevel.PURE_NORTH
        elif fusion_score <= 0.35:
            return FusionLevel.NORTH_LEANING
        elif fusion_score <= 0.65:
            return FusionLevel.BALANCED
        elif fusion_score <= 0.85:
            return FusionLevel.SOUTH_LEANING
        else:
            return FusionLevel.PURE_SOUTH
    
    def _calculate_cultural_distance(self,
                                      home: GeoLocation,
                                      current: GeoLocation) -> Dict[str, float]:
        distance_km = home.coordinate.distance_to(current.coordinate)
        
        max_possible_distance = 5000.0
        normalized_distance = min(distance_km / max_possible_distance, 1.0)
        
        home_region = home.region_type
        current_region = current.region_type
        
        if home_region == current_region:
            region_factor = 0.0
        elif home_region == RegionType.BORDER or current_region == RegionType.BORDER:
            region_factor = 0.4
        else:
            region_factor = 1.0
        
        return {
            "geographic_distance_km": round(distance_km, 2),
            "normalized_distance": round(normalized_distance, 3),
            "region_factor": region_factor,
            "total_cultural_distance": round(
                normalized_distance * 0.4 + region_factor * 0.6, 3
            )
        }
    
    def _generate_recommendations(self,
                                   home: GeoLocation,
                                   current: GeoLocation,
                                   fusion_score: float,
                                   dimension_scores: Dict[FusionDimension, float]) -> List[Dict[str, Any]]:
        recommendations = []
        
        home_region = home.region_type
        current_region = current.region_type
        
        is_southerner_in_north = (home_region == RegionType.SOUTH and 
                                   current_region == RegionType.NORTH)
        is_northerner_in_south = (home_region == RegionType.NORTH and 
                                   current_region == RegionType.SOUTH)
        
        if is_southerner_in_north:
            recommendations.append({
                "type": "climate_adaptation",
                "priority": "high",
                "title": "冬季取暖准备",
                "description": "北方冬季寒冷干燥，建议准备羽绒服、暖宝宝等保暖用品。集中供暖通常从11月15日开始。",
                "related_dimension": "climate",
                "impact_score": dimension_scores.get(FusionDimension.CLIMATE, 0.5)
            })
            
            recommendations.append({
                "type": "food_adaptation",
                "priority": "medium",
                "title": "饮食口味调整",
                "description": "北方饮食偏咸、偏油腻，建议尝试当地面食。可能需要一段时间适应口味差异。",
                "related_dimension": "food",
                "impact_score": dimension_scores.get(FusionDimension.FOOD, 0.5)
            })
        
        if is_northerner_in_south:
            recommendations.append({
                "type": "climate_adaptation",
                "priority": "high",
                "title": "夏季防暑准备",
                "description": "南方夏季炎热潮湿，梅雨季节需要注意防霉。空调使用率高，注意补充水分。",
                "related_dimension": "climate",
                "impact_score": dimension_scores.get(FusionDimension.CLIMATE, 0.5)
            })
            
            recommendations.append({
                "type": "food_adaptation",
                "priority": "medium",
                "title": "饮食口味调整",
                "description": "南方饮食偏甜、偏清淡，早茶文化发达。可能需要适应甜食和清淡口味。",
                "related_dimension": "food",
                "impact_score": dimension_scores.get(FusionDimension.FOOD, 0.5)
            })
        
        if is_southerner_in_north or is_northerner_in_south:
            recommendations.append({
                "type": "language_adaptation",
                "priority": "low",
                "title": "语言沟通",
                "description": "南北方言差异较大，建议使用普通话作为通用语。在南方可能会遇到各种方言。",
                "related_dimension": "language",
                "impact_score": dimension_scores.get(FusionDimension.LANGUAGE, 0.5)
            })
            
            recommendations.append({
                "type": "lifestyle_adaptation",
                "priority": "low",
                "title": "生活节奏",
                "description": "南方生活节奏相对较慢，夜生活更丰富。北方作息时间可能更早一些。",
                "related_dimension": "lifestyle",
                "impact_score": dimension_scores.get(FusionDimension.LIFESTYLE, 0.5)
            })
        
        if home_region == current_region and fusion_score >= 0.4:
            recommendations.append({
                "type": "balanced_profile",
                "priority": "info",
                "title": "融合型文化特征",
                "description": "您的偏好显示出南北融合的特征，可能更易于适应不同地域的文化差异。",
                "related_dimension": "balanced",
                "impact_score": fusion_score
            })
        
        return recommendations
    
    def _is_same_culture_circle(self, city1: str, city2: str) -> bool:
        circles = {
            "长三角": ["上海", "南京", "苏州", "杭州", "宁波", "无锡", "常州", "合肥"],
            "珠三角": ["广州", "深圳", "东莞", "佛山", "珠海", "中山", "惠州"],
            "京津冀": ["北京", "天津", "石家庄", "唐山", "保定", "廊坊"],
            "东北": ["沈阳", "大连", "哈尔滨", "长春", "齐齐哈尔", "大庆"],
            "成渝": ["成都", "重庆", "绵阳", "德阳", "自贡"],
            "华中": ["武汉", "长沙", "郑州", "南昌", "合肥"],
        }
        
        for circle, cities in circles.items():
            if city1 in cities and city2 in cities:
                return True
        
        return False
    
    def _create_default_location(self, region: RegionType) -> GeoLocation:
        if region == RegionType.SOUTH:
            from twin.geo_fence import GeoCoordinate
            return GeoLocation(
                coordinate=GeoCoordinate(31.2304, 121.4737),
                address="上海市, 中国",
                city="上海",
                province="上海市",
                region_type=RegionType.SOUTH,
                climate_zone=ClimateZone.SUBTROPICAL
            )
        else:
            from twin.geo_fence import GeoCoordinate
            return GeoLocation(
                coordinate=GeoCoordinate(39.9042, 116.4074),
                address="北京市, 中国",
                city="北京",
                province="北京市",
                region_type=RegionType.NORTH,
                climate_zone=ClimateZone.TEMPERATE
            )
    
    def get_profile(self, user_id: str) -> Optional[FusionProfile]:
        return self._profile_cache.get(user_id)
    
    def compare_profiles(self, profile1: FusionProfile, profile2: FusionProfile) -> Dict[str, Any]:
        score_diff = abs(profile1.fusion_score - profile2.fusion_score)
        
        dimension_diffs = {}
        for dim_name in profile1.dimension_scores:
            if dim_name in profile2.dimension_scores:
                dimension_diffs[dim_name] = abs(
                    profile1.dimension_scores[dim_name] - 
                    profile2.dimension_scores[dim_name]
                )
        
        return {
            "fusion_score_difference": round(score_diff, 3),
            "dimension_differences": {k: round(v, 3) for k, v in dimension_diffs.items()},
            "similarity_score": round(1.0 - score_diff, 3),
            "profile1_level": profile1.fusion_level.value,
            "profile2_level": profile2.fusion_level.value
        }
    
    def _save_profile_to_file(self, profile: FusionProfile):
        profile_dir = Path("data/profiles")
        profile_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            filepath = profile_dir / f"{profile.user_id}_profile.json"
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(profile.to_dict(), f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"Failed to save profile: {e}")


class FusionVisualizer:
    FUSION_COLORS = {
        FusionLevel.PURE_NORTH: "#4e79a7",
        FusionLevel.NORTH_LEANING: "#6b9dc5",
        FusionLevel.BALANCED: "#9c755f",
        FusionLevel.SOUTH_LEANING: "#f5a95f",
        FusionLevel.PURE_SOUTH: "#f28e2c",
    }
    
    FUSION_DESCRIPTIONS = {
        FusionLevel.PURE_NORTH: "典型北方文化特征",
        FusionLevel.NORTH_LEANING: "偏向北方文化",
        FusionLevel.BALANCED: "南北文化融合",
        FusionLevel.SOUTH_LEANING: "偏向南方文化",
        FusionLevel.PURE_SOUTH: "典型南方文化特征",
    }
    
    @classmethod
    def get_fusion_color(cls, fusion_score: float) -> str:
        if fusion_score <= 0.15:
            return cls.FUSION_COLORS[FusionLevel.PURE_NORTH]
        elif fusion_score <= 0.35:
            return cls.FUSION_COLORS[FusionLevel.NORTH_LEANING]
        elif fusion_score <= 0.65:
            return cls.FUSION_COLORS[FusionLevel.BALANCED]
        elif fusion_score <= 0.85:
            return cls.FUSION_COLORS[FusionLevel.SOUTH_LEANING]
        else:
            return cls.FUSION_COLORS[FusionLevel.PURE_SOUTH]
    
    @classmethod
    def get_fusion_description(cls, fusion_level: FusionLevel) -> str:
        return cls.FUSION_DESCRIPTIONS.get(fusion_level, "未知")
    
    @classmethod
    def create_fusion_gauge_data(cls, profile: FusionProfile) -> Dict[str, Any]:
        return {
            "value": profile.fusion_percentage,
            "color": cls.get_fusion_color(profile.fusion_score),
            "level": profile.fusion_level.value,
            "description": cls.get_fusion_description(profile.fusion_level),
            "dimensions": [
                {
                    "name": "饮食文化",
                    "score": round(profile.dimension_scores.get("food", 0.5) * 100, 1),
                    "color": cls.get_fusion_color(profile.dimension_scores.get("food", 0.5))
                },
                {
                    "name": "气候适应",
                    "score": round(profile.dimension_scores.get("climate", 0.5) * 100, 1),
                    "color": cls.get_fusion_color(profile.dimension_scores.get("climate", 0.5))
                },
                {
                    "name": "语言文化",
                    "score": round(profile.dimension_scores.get("language", 0.5) * 100, 1),
                    "color": cls.get_fusion_color(profile.dimension_scores.get("language", 0.5))
                },
                {
                    "name": "生活方式",
                    "score": round(profile.dimension_scores.get("lifestyle", 0.5) * 100, 1),
                    "color": cls.get_fusion_color(profile.dimension_scores.get("lifestyle", 0.5))
                },
                {
                    "name": "社交习惯",
                    "score": round(profile.dimension_scores.get("social", 0.5) * 100, 1),
                    "color": cls.get_fusion_color(profile.dimension_scores.get("social", 0.5))
                }
            ]
        }
