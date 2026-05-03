from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union, Callable
from enum import Enum
import math
from datetime import datetime, date
import logging

from twin.geo_fence import RegionType, GeoLocation, GeoCoordinate, ClimateZone

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Season(Enum):
    SPRING = "spring"
    SUMMER = "summer"
    AUTUMN = "autumn"
    WINTER = "winter"


class ComfortLevel(Enum):
    EXTREMELY_COMFORTABLE = "extremely_comfortable"
    COMFORTABLE = "comfortable"
    MILDLY_UNCOMFORTABLE = "mildly_uncomfortable"
    UNCOMFORTABLE = "uncomfortable"
    VERY_UNCOMFORTABLE = "very_uncomfortable"
    EXTREMELY_UNCOMFORTABLE = "extremely_uncomfortable"


@dataclass
class ClimateEnvironment:
    latitude: float
    longitude: float
    
    season: Season = Season.WINTER
    
    avg_temp: float = 0.0
    min_temp: float = 0.0
    max_temp: float = 0.0
    
    relative_humidity: float = 50.0
    dew_point: float = 0.0
    
    sunshine_hours_per_day: float = 6.0
    cloud_cover: float = 0.5
    
    wind_speed: float = 2.0
    wind_chill_factor: float = 1.0
    
    region_type: RegionType = RegionType.UNKNOWN
    climate_zone: ClimateZone = ClimateZone.TEMPERATE
    
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def temp_variation(self) -> float:
        return self.max_temp - self.min_temp
    
    @property
    def apparent_temp(self) -> float:
        return self._calculate_apparent_temperature()
    
    def _calculate_apparent_temperature(self) -> float:
        temp = self.avg_temp
        
        if temp > 20:
            humidity_factor = (self.relative_humidity / 100) * 2
            temp += humidity_factor
        elif temp < 10:
            wind_factor = self.wind_speed * 0.5
            temp -= wind_factor
        
        return round(temp, 1)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "latitude": self.latitude,
            "longitude": self.longitude,
            "season": self.season.value,
            "avg_temp": self.avg_temp,
            "min_temp": self.min_temp,
            "max_temp": self.max_temp,
            "relative_humidity": self.relative_humidity,
            "dew_point": self.dew_point,
            "sunshine_hours_per_day": self.sunshine_hours_per_day,
            "cloud_cover": self.cloud_cover,
            "wind_speed": self.wind_speed,
            "wind_chill_factor": self.wind_chill_factor,
            "region_type": self.region_type.value,
            "climate_zone": self.climate_zone.value,
            "apparent_temp": self.apparent_temp,
            "temp_variation": self.temp_variation
        }


@dataclass
class ComfortCurvePoint:
    temp: float
    humidity: float
    comfort_score: float
    discomfort_factors: Dict[str, float] = field(default_factory=dict)


@dataclass
class DiscomfortIndex:
    overall_score: float
    
    temperature_penalty: float = 0.0
    humidity_penalty: float = 0.0
    wind_penalty: float = 0.0
    sunshine_penalty: float = 0.0
    temp_variation_penalty: float = 0.0
    
    comfort_level: ComfortLevel = ComfortLevel.COMFORTABLE
    primary_discomfort: str = ""
    adaptation_tips: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "overall_score": round(self.overall_score, 2),
            "comfort_level": self.comfort_level.value,
            "primary_discomfort": self.primary_discomfort,
            "penalties": {
                "temperature": round(self.temperature_penalty, 2),
                "humidity": round(self.humidity_penalty, 2),
                "wind": round(self.wind_penalty, 2),
                "sunshine": round(self.sunshine_penalty, 2),
                "temp_variation": round(self.temp_variation_penalty, 2)
            },
            "adaptation_tips": self.adaptation_tips
        }


class ClimateEnvironmentFactory:
    QINLING_HUAIHE_LAT = 33.5
    IDEAL_COMFORT_TEMP = 22.0
    IDEAL_HUMIDITY = 50.0
    IDEAL_SUNSHINE_HOURS = 8.0
    IDEAL_WIND_SPEED = 2.5
    
    LATITUDE_TEMP_SENSITIVITY = {
        Season.SPRING: 0.4,
        Season.SUMMER: 0.25,
        Season.AUTUMN: 0.4,
        Season.WINTER: 0.6
    }
    
    SEASONAL_TEMP_BASE = {
        Season.SPRING: {"north": 12, "south": 18},
        Season.SUMMER: {"north": 26, "south": 30},
        Season.AUTUMN: {"north": 12, "south": 18},
        Season.WINTER: {"north": -5, "south": 12}
    }
    
    SEASONAL_HUMIDITY_BASE = {
        Season.SPRING: {"north": 40, "south": 65},
        Season.SUMMER: {"north": 55, "south": 80},
        Season.AUTUMN: {"north": 45, "south": 60},
        Season.WINTER: {"north": 35, "south": 55}
    }
    
    SEASONAL_SUNSHINE_HOURS = {
        Season.SPRING: {"north": 7.0, "south": 5.5},
        Season.SUMMER: {"north": 8.5, "south": 7.0},
        Season.AUTUMN: {"north": 6.5, "south": 5.0},
        Season.WINTER: {"north": 5.0, "south": 4.0}
    }
    
    @classmethod
    def create_from_location(cls,
                              location: GeoLocation,
                              season: Optional[Season] = None,
                              date_obj: Optional[date] = None) -> ClimateEnvironment:
        if season is None and date_obj is None:
            date_obj = datetime.now().date()
        
        if date_obj is not None:
            season = cls._determine_season(date_obj)
        
        latitude = location.coordinate.lat
        longitude = location.coordinate.lng
        
        region_type = location.region_type
        
        base_temp = cls._calculate_base_temperature(latitude, season, region_type)
        temp_variation = cls._calculate_temp_variation(latitude, season)
        
        base_humidity = cls._calculate_base_humidity(latitude, season, region_type)
        dew_point = cls._calculate_dew_point(base_temp, base_humidity)
        
        sunshine_hours = cls._calculate_sunshine_hours(latitude, season, region_type)
        cloud_cover = cls._calculate_cloud_cover(base_humidity, season)
        
        wind_speed = cls._calculate_wind_speed(latitude, season)
        wind_chill = cls._calculate_wind_chill(base_temp, wind_speed)
        
        return ClimateEnvironment(
            latitude=latitude,
            longitude=longitude,
            season=season,
            avg_temp=round(base_temp, 1),
            min_temp=round(base_temp - temp_variation / 2, 1),
            max_temp=round(base_temp + temp_variation / 2, 1),
            relative_humidity=round(base_humidity, 1),
            dew_point=round(dew_point, 1),
            sunshine_hours_per_day=round(sunshine_hours, 1),
            cloud_cover=round(cloud_cover, 2),
            wind_speed=round(wind_speed, 1),
            wind_chill_factor=round(wind_chill, 2),
            region_type=region_type,
            climate_zone=location.climate_zone,
            metadata={
                "city": location.city,
                "province": location.province,
                "calculation_method": "latitude_based_dynamic_model"
            }
        )
    
    @classmethod
    def _determine_season(cls, date_obj: date) -> Season:
        month = date_obj.month
        
        if month in [3, 4, 5]:
            return Season.SPRING
        elif month in [6, 7, 8]:
            return Season.SUMMER
        elif month in [9, 10, 11]:
            return Season.AUTUMN
        else:
            return Season.WINTER
    
    @classmethod
    def _calculate_base_temperature(cls,
                                      latitude: float,
                                      season: Season,
                                      region_type: RegionType) -> float:
        if region_type == RegionType.NORTH:
            base_north = cls.SEASONAL_TEMP_BASE[season]["north"]
            lat_offset = (latitude - 40) * cls.LATITUDE_TEMP_SENSITIVITY[season]
            return base_north - lat_offset
        
        elif region_type == RegionType.SOUTH:
            base_south = cls.SEASONAL_TEMP_BASE[season]["south"]
            lat_offset = (latitude - 25) * cls.LATITUDE_TEMP_SENSITIVITY[season] * 0.5
            return base_south - lat_offset
        
        else:
            boundary_temp = (cls.SEASONAL_TEMP_BASE[season]["north"] + 
                            cls.SEASONAL_TEMP_BASE[season]["south"]) / 2
            lat_offset = (latitude - cls.QINLING_HUAIHE_LAT) * cls.LATITUDE_TEMP_SENSITIVITY[season]
            return boundary_temp - lat_offset
    
    @classmethod
    def _calculate_temp_variation(cls, latitude: float, season: Season) -> float:
        base_variation = {
            Season.SPRING: 12,
            Season.SUMMER: 8,
            Season.AUTUMN: 10,
            Season.WINTER: 15
        }
        
        lat_factor = 1.0 + (latitude - 33.5) * 0.02
        
        return base_variation[season] * lat_factor
    
    @classmethod
    def _calculate_base_humidity(cls,
                                   latitude: float,
                                   season: Season,
                                   region_type: RegionType) -> float:
        if region_type == RegionType.NORTH:
            base = cls.SEASONAL_HUMIDITY_BASE[season]["north"]
        elif region_type == RegionType.SOUTH:
            base = cls.SEASONAL_HUMIDITY_BASE[season]["south"]
        else:
            base = (cls.SEASONAL_HUMIDITY_BASE[season]["north"] + 
                   cls.SEASONAL_HUMIDITY_BASE[season]["south"]) / 2
        
        lat_effect = (latitude - 33.5) * -0.3
        
        return max(20, min(95, base + lat_effect))
    
    @classmethod
    def _calculate_dew_point(cls, temperature: float, humidity: float) -> float:
        a = 17.27
        b = 237.7
        
        alpha = ((a * temperature) / (b + temperature)) + math.log(humidity / 100.0)
        
        dew_point = (b * alpha) / (a - alpha)
        
        return dew_point
    
    @classmethod
    def _calculate_sunshine_hours(cls,
                                    latitude: float,
                                    season: Season,
                                    region_type: RegionType) -> float:
        if region_type == RegionType.NORTH:
            base = cls.SEASONAL_SUNSHINE_HOURS[season]["north"]
        elif region_type == RegionType.SOUTH:
            base = cls.SEASONAL_SUNSHINE_HOURS[season]["south"]
        else:
            base = (cls.SEASONAL_SUNSHINE_HOURS[season]["north"] + 
                   cls.SEASONAL_SUNSHINE_HOURS[season]["south"]) / 2
        
        lat_effect = (latitude - 33.5) * 0.05
        
        return max(2, min(14, base + lat_effect))
    
    @classmethod
    def _calculate_cloud_cover(cls, humidity: float, season: Season) -> float:
        base_cloud = humidity / 100 * 0.8
        
        seasonal_factor = {
            Season.SPRING: 1.1,
            Season.SUMMER: 1.2,
            Season.AUTUMN: 0.9,
            Season.WINTER: 0.8
        }
        
        return min(1.0, base_cloud * seasonal_factor[season])
    
    @classmethod
    def _calculate_wind_speed(cls, latitude: float, season: Season) -> float:
        base_wind = {
            Season.SPRING: 3.5,
            Season.SUMMER: 2.0,
            Season.AUTUMN: 2.5,
            Season.WINTER: 4.0
        }
        
        lat_effect = (latitude - 33.5) * 0.05
        
        return max(0.5, base_wind[season] + lat_effect)
    
    @classmethod
    def _calculate_wind_chill(cls, temperature: float, wind_speed: float) -> float:
        if temperature > 10:
            return 1.0
        
        wind_factor = 1.0 + (wind_speed * 0.05)
        
        temp_factor = 1.0 + ((10 - temperature) * 0.02)
        
        return wind_factor * temp_factor


class ComfortIndexEngine:
    COMFORT_WEIGHTS = {
        "temperature": 0.40,
        "humidity": 0.25,
        "wind": 0.15,
        "sunshine": 0.10,
        "temp_variation": 0.10
    }
    
    COMFORT_LEVEL_THRESHOLDS = [
        (0.10, ComfortLevel.EXTREMELY_COMFORTABLE),
        (0.25, ComfortLevel.COMFORTABLE),
        (0.40, ComfortLevel.MILDLY_UNCOMFORTABLE),
        (0.55, ComfortLevel.UNCOMFORTABLE),
        (0.75, ComfortLevel.VERY_UNCOMFORTABLE),
        (1.00, ComfortLevel.EXTREMELY_UNCOMFORTABLE)
    ]
    
    IDEAL_TEMP_MIN = 18.0
    IDEAL_TEMP_MAX = 26.0
    IDEAL_HUMIDITY_MIN = 40.0
    IDEAL_HUMIDITY_MAX = 60.0
    IDEAL_WIND_MIN = 1.0
    IDEAL_WIND_MAX = 5.0
    IDEAL_SUNSHINE_MIN = 4.0
    IDEAL_SUNSHINE_MAX = 10.0
    IDEAL_TEMP_VARIATION_MAX = 15.0
    
    @classmethod
    def calculate_discomfort_index(cls, env: ClimateEnvironment) -> DiscomfortIndex:
        temp_penalty = cls._calculate_temperature_penalty(env)
        humidity_penalty = cls._calculate_humidity_penalty(env)
        wind_penalty = cls._calculate_wind_penalty(env)
        sunshine_penalty = cls._calculate_sunshine_penalty(env)
        temp_variation_penalty = cls._calculate_temp_variation_penalty(env)
        
        weighted_score = (
            temp_penalty * cls.COMFORT_WEIGHTS["temperature"] +
            humidity_penalty * cls.COMFORT_WEIGHTS["humidity"] +
            wind_penalty * cls.COMFORT_WEIGHTS["wind"] +
            sunshine_penalty * cls.COMFORT_WEIGHTS["sunshine"] +
            temp_variation_penalty * cls.COMFORT_WEIGHTS["temp_variation"]
        )
        
        comfort_level = cls._determine_comfort_level(weighted_score)
        
        primary_discomfort = cls._identify_primary_discomfort(
            temp_penalty, humidity_penalty, wind_penalty, sunshine_penalty, temp_variation_penalty
        )
        
        adaptation_tips = cls._generate_adaptation_tips(
            env, temp_penalty, humidity_penalty, wind_penalty, sunshine_penalty, temp_variation_penalty
        )
        
        return DiscomfortIndex(
            overall_score=weighted_score,
            temperature_penalty=temp_penalty,
            humidity_penalty=humidity_penalty,
            wind_penalty=wind_penalty,
            sunshine_penalty=sunshine_penalty,
            temp_variation_penalty=temp_variation_penalty,
            comfort_level=comfort_level,
            primary_discomfort=primary_discomfort,
            adaptation_tips=adaptation_tips
        )
    
    @classmethod
    def compare_environments(cls,
                              source_env: ClimateEnvironment,
                              target_env: ClimateEnvironment) -> Dict[str, Any]:
        source_index = cls.calculate_discomfort_index(source_env)
        target_index = cls.calculate_discomfort_index(target_env)
        
        score_diff = target_index.overall_score - source_index.overall_score
        
        comfort_improvement = score_diff < 0
        
        env_diff = {
            "temp_diff": target_env.avg_temp - source_env.avg_temp,
            "humidity_diff": target_env.relative_humidity - source_env.relative_humidity,
            "wind_diff": target_env.wind_speed - source_env.wind_speed,
            "sunshine_diff": target_env.sunshine_hours_per_day - source_env.sunshine_hours_per_day,
            "temp_variation_diff": target_env.temp_variation - source_env.temp_variation
        }
        
        transition_pain = cls._calculate_transition_pain(source_index, target_index, env_diff)
        
        return {
            "source": {
                "environment": source_env.to_dict(),
                "discomfort_index": source_index.to_dict()
            },
            "target": {
                "environment": target_env.to_dict(),
                "discomfort_index": target_index.to_dict()
            },
            "comparison": {
                "score_difference": round(score_diff, 3),
                "comfort_improvement": comfort_improvement,
                "environment_differences": {k: round(v, 2) for k, v in env_diff.items()},
                "transition_pain": transition_pain
            },
            "adaptation_analysis": cls._generate_adaptation_analysis(
                source_env, target_env, source_index, target_index
            )
        }
    
    @classmethod
    def _calculate_temperature_penalty(cls, env: ClimateEnvironment) -> float:
        temp = env.avg_temp
        
        if cls.IDEAL_TEMP_MIN <= temp <= cls.IDEAL_TEMP_MAX:
            center = (cls.IDEAL_TEMP_MIN + cls.IDEAL_TEMP_MAX) / 2
            distance = abs(temp - center)
            max_distance = (cls.IDEAL_TEMP_MAX - cls.IDEAL_TEMP_MIN) / 2
            if max_distance > 0:
                return (distance / max_distance) * 0.15
            return 0.0
        
        elif temp < cls.IDEAL_TEMP_MIN:
            cold_degree = cls.IDEAL_TEMP_MIN - temp
            penalty = min(1.0, cold_degree / 30)
            return 0.15 + penalty * 0.85
        
        else:
            hot_degree = temp - cls.IDEAL_TEMP_MAX
            penalty = min(1.0, hot_degree / 20)
            return 0.15 + penalty * 0.85
    
    @classmethod
    def _calculate_humidity_penalty(cls, env: ClimateEnvironment) -> float:
        humidity = env.relative_humidity
        
        if cls.IDEAL_HUMIDITY_MIN <= humidity <= cls.IDEAL_HUMIDITY_MAX:
            center = (cls.IDEAL_HUMIDITY_MIN + cls.IDEAL_HUMIDITY_MAX) / 2
            distance = abs(humidity - center)
            max_distance = (cls.IDEAL_HUMIDITY_MAX - cls.IDEAL_HUMIDITY_MIN) / 2
            if max_distance > 0:
                return (distance / max_distance) * 0.1
            return 0.0
        
        elif humidity < cls.IDEAL_HUMIDITY_MIN:
            dry_degree = cls.IDEAL_HUMIDITY_MIN - humidity
            penalty = min(1.0, dry_degree / 40)
            return 0.1 + penalty * 0.9
        
        else:
            humid_degree = humidity - cls.IDEAL_HUMIDITY_MAX
            penalty = min(1.0, humid_degree / 40)
            return 0.1 + penalty * 0.9
    
    @classmethod
    def _calculate_wind_penalty(cls, env: ClimateEnvironment) -> float:
        wind = env.wind_speed
        temp = env.avg_temp
        
        if temp < 5:
            wind_chill_effect = 1.5
        elif temp < 15:
            wind_chill_effect = 1.2
        else:
            wind_chill_effect = 1.0
        
        if cls.IDEAL_WIND_MIN <= wind <= cls.IDEAL_WIND_MAX:
            return 0.1
        elif wind < cls.IDEAL_WIND_MIN:
            calm_penalty = (cls.IDEAL_WIND_MIN - wind) / 10
            return 0.1 + calm_penalty * 0.5
        else:
            wind_penalty = (wind - cls.IDEAL_WIND_MAX) / 15
            return min(1.0, 0.1 + wind_penalty * 0.9 * wind_chill_effect)
    
    @classmethod
    def _calculate_sunshine_penalty(cls, env: ClimateEnvironment) -> float:
        sunshine = env.sunshine_hours_per_day
        temp = env.avg_temp
        
        if temp > 30:
            heat_amplifier = 1.3
        else:
            heat_amplifier = 1.0
        
        if cls.IDEAL_SUNSHINE_MIN <= sunshine <= cls.IDEAL_SUNSHINE_MAX:
            return 0.05
        elif sunshine < cls.IDEAL_SUNSHINE_MIN:
            darkness_penalty = (cls.IDEAL_SUNSHINE_MIN - sunshine) / 4
            return 0.05 + darkness_penalty * 0.8
        else:
            sun_penalty = (sunshine - cls.IDEAL_SUNSHINE_MAX) / 4
            return min(1.0, 0.05 + sun_penalty * 0.9 * heat_amplifier)
    
    @classmethod
    def _calculate_temp_variation_penalty(cls, env: ClimateEnvironment) -> float:
        variation = env.temp_variation
        
        if variation <= cls.IDEAL_TEMP_VARIATION_MAX:
            return variation / cls.IDEAL_TEMP_VARIATION_MAX * 0.2
        else:
            excess_variation = variation - cls.IDEAL_TEMP_VARIATION_MAX
            excess_penalty = excess_variation / 20
            return min(1.0, 0.2 + excess_penalty * 0.8)
    
    @classmethod
    def _determine_comfort_level(cls, score: float) -> ComfortLevel:
        for threshold, level in cls.COMFORT_LEVEL_THRESHOLDS:
            if score <= threshold:
                return level
        return ComfortLevel.EXTREMELY_UNCOMFORTABLE
    
    @classmethod
    def _identify_primary_discomfort(cls,
                                       temp_penalty: float,
                                       humidity_penalty: float,
                                       wind_penalty: float,
                                       sunshine_penalty: float,
                                       temp_variation_penalty: float) -> str:
        penalties = {
            "温度不适": temp_penalty,
            "湿度不适": humidity_penalty,
            "风力不适": wind_penalty,
            "日照不适": sunshine_penalty,
            "温差过大": temp_variation_penalty
        }
        
        max_penalty = max(penalties.values())
        
        if max_penalty < 0.3:
            return "环境舒适"
        
        for name, penalty in penalties.items():
            if penalty == max_penalty:
                return name
        
        return "综合不适"
    
    @classmethod
    def _generate_adaptation_tips(cls,
                                    env: ClimateEnvironment,
                                    temp_penalty: float,
                                    humidity_penalty: float,
                                    wind_penalty: float,
                                    sunshine_penalty: float,
                                    temp_variation_penalty: float) -> List[str]:
        tips = []
        
        if temp_penalty > 0.4:
            if env.avg_temp < cls.IDEAL_TEMP_MIN:
                tips.append(f"气温{env.avg_temp:.0f}℃，建议穿着羽绒服、保暖内衣等厚重衣物")
                tips.append("室内使用加湿器，保持空气湿润")
            elif env.avg_temp > cls.IDEAL_TEMP_MAX:
                tips.append(f"气温{env.avg_temp:.0f}℃，注意防暑降温，多喝水")
                tips.append("避免中午时段外出，选择清晨或傍晚活动")
        
        if humidity_penalty > 0.3:
            if env.relative_humidity < cls.IDEAL_HUMIDITY_MIN:
                tips.append(f"空气湿度{env.relative_humidity:.0f}%，较为干燥，建议使用加湿器")
                tips.append("多喝水，使用保湿护肤品")
            elif env.relative_humidity > cls.IDEAL_HUMIDITY_MAX:
                tips.append(f"空气湿度{env.relative_humidity:.0f}%，较为潮湿，建议使用除湿机")
                tips.append("注意衣物防霉，保持室内通风")
        
        if wind_penalty > 0.3:
            if env.wind_speed > cls.IDEAL_WIND_MAX:
                tips.append(f"风速{env.wind_speed:.1f}m/s，注意防风，出门佩戴口罩")
                if env.avg_temp < 10:
                    tips.append("寒风刺骨，注意面部和手部保暖")
        
        if sunshine_penalty > 0.3:
            if env.sunshine_hours_per_day > cls.IDEAL_SUNSHINE_MAX:
                tips.append(f"日照{env.sunshine_hours_per_day:.1f}小时/天，注意防晒，使用太阳镜和防晒霜")
            elif env.sunshine_hours_per_day < cls.IDEAL_SUNSHINE_MIN:
                tips.append(f"日照{env.sunshine_hours_per_day:.1f}小时/天，天气阴沉，注意补充维生素D")
        
        if temp_variation_penalty > 0.3:
            tips.append(f"昼夜温差{env.temp_variation:.0f}℃，建议采用'洋葱式'穿衣法")
            tips.append("早晚注意增减衣物，预防感冒")
        
        return tips
    
    @classmethod
    def _calculate_transition_pain(cls,
                                     source_index: DiscomfortIndex,
                                     target_index: DiscomfortIndex,
                                     env_diff: Dict[str, float]) -> float:
        score_diff = abs(target_index.overall_score - source_index.overall_score)
        
        env_change_magnitude = (
            abs(env_diff.get("temp_diff", 0)) / 15 +
            abs(env_diff.get("humidity_diff", 0)) / 30 +
            abs(env_diff.get("wind_diff", 0)) / 5 +
            abs(env_diff.get("sunshine_diff", 0)) / 4 +
            abs(env_diff.get("temp_variation_diff", 0)) / 10
        ) / 5
        
        is_worsening = target_index.overall_score > source_index.overall_score
        
        if is_worsening:
            pain_factor = 1.5
        else:
            pain_factor = 0.7
        
        base_pain = score_diff * 0.6 + env_change_magnitude * 0.4
        
        return min(1.0, base_pain * pain_factor)
    
    @classmethod
    def _generate_adaptation_analysis(cls,
                                        source_env: ClimateEnvironment,
                                        target_env: ClimateEnvironment,
                                        source_index: DiscomfortIndex,
                                        target_index: DiscomfortIndex) -> Dict[str, Any]:
        analysis = {
            "difficulty_assessment": "",
            "key_challenges": [],
            "adaptation_strategies": [],
            "estimated_adaptation_days": 30
        }
        
        score_diff = target_index.overall_score - source_index.overall_score
        env_change = abs(target_env.avg_temp - source_env.avg_temp)
        
        if score_diff > 0.3:
            analysis["difficulty_assessment"] = "适应难度较高"
            analysis["estimated_adaptation_days"] = 60
        elif score_diff > 0.15:
            analysis["difficulty_assessment"] = "适应难度中等"
            analysis["estimated_adaptation_days"] = 45
        elif score_diff > -0.1:
            analysis["difficulty_assessment"] = "适应难度较低"
            analysis["estimated_adaptation_days"] = 30
        else:
            analysis["difficulty_assessment"] = "环境改善，适应轻松"
            analysis["estimated_adaptation_days"] = 15
        
        temp_diff = target_env.avg_temp - source_env.avg_temp
        humidity_diff = target_env.relative_humidity - source_env.relative_humidity
        
        if abs(temp_diff) > 10:
            if temp_diff > 0:
                analysis["key_challenges"].append(f"气温大幅上升 {temp_diff:+.0f}℃，需要适应更热的天气")
            else:
                analysis["key_challenges"].append(f"气温大幅下降 {temp_diff:+.0f}℃，需要适应更冷的天气")
        
        if abs(humidity_diff) > 20:
            if humidity_diff > 0:
                analysis["key_challenges"].append(f"湿度增加 {humidity_diff:+.0f}%，需要适应更潮湿的环境")
            else:
                analysis["key_challenges"].append(f"湿度减少 {abs(humidity_diff):.0f}%，需要适应更干燥的环境")
        
        if target_index.temperature_penalty > 0.4:
            if target_env.avg_temp < 10:
                analysis["adaptation_strategies"].extend([
                    "逐步增加户外活动时间，让身体适应低温",
                    "准备多层次的保暖衣物：羽绒服、保暖内衣、围巾、手套",
                    "室内使用加湿器，预防皮肤干燥和呼吸道问题"
                ])
            elif target_env.avg_temp > 30:
                analysis["adaptation_strategies"].extend([
                    "避免中午时段外出，选择清晨或傍晚活动",
                    "常备藿香正气水等防暑药品",
                    "多喝水，注意补充电解质"
                ])
        
        if target_index.humidity_penalty > 0.4:
            if target_env.relative_humidity > 70:
                analysis["adaptation_strategies"].extend([
                    "使用除湿机控制室内湿度",
                    "注意衣物防霉，晴天及时晾晒",
                    "饮食上多吃祛湿食物，如薏米、红豆"
                ])
            elif target_env.relative_humidity < 35:
                analysis["adaptation_strategies"].extend([
                    "使用加湿器增加空气湿度",
                    "多喝水，使用保湿护肤品",
                    "室内摆放绿植，改善微气候"
                ])
        
        return analysis
