from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union
from enum import Enum
import math
from datetime import datetime, date
import logging

from twin.geo_fence import RegionType, GeoLocation, GeoCoordinate, ClimateZone
from twin.environment_model import (
    ClimateEnvironment, ClimateEnvironmentFactory,
    ComfortIndexEngine, DiscomfortIndex,
    Season, ComfortLevel
)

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
    
    source_environment: Optional[ClimateEnvironment] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "heating_days_per_year": self.heating_days_per_year,
            "heating_hours_per_day": self.heating_hours_per_day,
            "heating_power_kw": self.heating_power_kw,
            "cooling_days_per_year": self.cooling_days_per_year,
            "cooling_hours_per_day": self.cooling_hours_per_day,
            "cooling_power_kw": self.cooling_power_kw,
            "electricity_price_per_kwh": self.electricity_price_per_kwh,
            "heating_type": self.heating_type.value,
            "cooling_type": self.cooling_type.value,
            "efficiency_factor": self.efficiency_factor
        }


class DynamicEnergyModel:
    HEATING_THRESHOLD_TEMP = 16.0
    COOLING_THRESHOLD_TEMP = 26.0
    
    HEATING_HOURS_BY_TEMP = {
        -20: 24,
        -10: 20,
        0: 16,
        10: 12,
        16: 0
    }
    
    COOLING_HOURS_BY_TEMP = {
        26: 0,
        30: 8,
        35: 14,
        40: 20
    }
    
    HEATING_POWER_BY_TEMP = {
        -20: 3.5,
        -10: 3.0,
        0: 2.5,
        10: 2.0,
        16: 0
    }
    
    COOLING_POWER_BY_TEMP = {
        26: 0,
        30: 1.5,
        35: 2.0,
        40: 2.5
    }
    
    @classmethod
    def calculate_heating_days(cls, env: ClimateEnvironment) -> int:
        avg_temp = env.avg_temp
        
        if avg_temp >= cls.HEATING_THRESHOLD_TEMP:
            return 0
        
        season = env.season
        
        if season == Season.WINTER:
            base_days = 120
        elif season == Season.SPRING or season == Season.AUTUMN:
            base_days = 30
        else:
            base_days = 0
        
        latitude = env.latitude
        lat_factor = 1.0 + (latitude - 33.5) * 0.03
        
        temp_factor = 1.0 + (cls.HEATING_THRESHOLD_TEMP - avg_temp) / 20
        
        return int(base_days * lat_factor * temp_factor)
    
    @classmethod
    def calculate_heating_hours_per_day(cls, env: ClimateEnvironment) -> float:
        avg_temp = env.avg_temp
        
        if avg_temp >= cls.HEATING_THRESHOLD_TEMP:
            return 0.0
        
        sorted_temps = sorted(cls.HEATING_HOURS_BY_TEMP.keys())
        
        if avg_temp <= sorted_temps[0]:
            return cls.HEATING_HOURS_BY_TEMP[sorted_temps[0]]
        
        for i in range(len(sorted_temps) - 1):
            t1, t2 = sorted_temps[i], sorted_temps[i + 1]
            if t1 <= avg_temp <= t2:
                ratio = (avg_temp - t1) / (t2 - t1)
                hours1 = cls.HEATING_HOURS_BY_TEMP[t1]
                hours2 = cls.HEATING_HOURS_BY_TEMP[t2]
                return hours1 + (hours2 - hours1) * ratio
        
        return 0.0
    
    @classmethod
    def calculate_heating_power(cls, env: ClimateEnvironment) -> float:
        avg_temp = env.avg_temp
        
        if avg_temp >= cls.HEATING_THRESHOLD_TEMP:
            return 0.0
        
        sorted_temps = sorted(cls.HEATING_POWER_BY_TEMP.keys())
        
        if avg_temp <= sorted_temps[0]:
            return cls.HEATING_POWER_BY_TEMP[sorted_temps[0]]
        
        for i in range(len(sorted_temps) - 1):
            t1, t2 = sorted_temps[i], sorted_temps[i + 1]
            if t1 <= avg_temp <= t2:
                ratio = (avg_temp - t1) / (t2 - t1)
                power1 = cls.HEATING_POWER_BY_TEMP[t1]
                power2 = cls.HEATING_POWER_BY_TEMP[t2]
                return power1 + (power2 - power1) * ratio
        
        return 2.0
    
    @classmethod
    def calculate_cooling_days(cls, env: ClimateEnvironment) -> int:
        avg_temp = env.avg_temp
        
        if avg_temp <= cls.COOLING_THRESHOLD_TEMP:
            return 0
        
        season = env.season
        
        if season == Season.SUMMER:
            base_days = 120
        elif season == Season.SPRING or season == Season.AUTUMN:
            base_days = 20
        else:
            base_days = 0
        
        latitude = env.latitude
        lat_factor = 1.0 - (latitude - 33.5) * 0.025
        
        temp_factor = 1.0 + (avg_temp - cls.COOLING_THRESHOLD_TEMP) / 15
        
        return int(base_days * max(0.5, lat_factor) * temp_factor)
    
    @classmethod
    def calculate_cooling_hours_per_day(cls, env: ClimateEnvironment) -> float:
        avg_temp = env.avg_temp
        
        if avg_temp <= cls.COOLING_THRESHOLD_TEMP:
            return 0.0
        
        sorted_temps = sorted(cls.COOLING_HOURS_BY_TEMP.keys())
        
        if avg_temp >= sorted_temps[-1]:
            return cls.COOLING_HOURS_BY_TEMP[sorted_temps[-1]]
        
        for i in range(len(sorted_temps) - 1):
            t1, t2 = sorted_temps[i], sorted_temps[i + 1]
            if t1 <= avg_temp <= t2:
                ratio = (avg_temp - t1) / (t2 - t1)
                hours1 = cls.COOLING_HOURS_BY_TEMP[t1]
                hours2 = cls.COOLING_HOURS_BY_TEMP[t2]
                return hours1 + (hours2 - hours1) * ratio
        
        return 0.0
    
    @classmethod
    def calculate_cooling_power(cls, env: ClimateEnvironment) -> float:
        avg_temp = env.avg_temp
        
        if avg_temp <= cls.COOLING_THRESHOLD_TEMP:
            return 0.0
        
        sorted_temps = sorted(cls.COOLING_POWER_BY_TEMP.keys())
        
        if avg_temp >= sorted_temps[-1]:
            return cls.COOLING_POWER_BY_TEMP[sorted_temps[-1]]
        
        for i in range(len(sorted_temps) - 1):
            t1, t2 = sorted_temps[i], sorted_temps[i + 1]
            if t1 <= avg_temp <= t2:
                ratio = (avg_temp - t1) / (t2 - t1)
                power1 = cls.COOLING_POWER_BY_TEMP[t1]
                power2 = cls.COOLING_POWER_BY_TEMP[t2]
                return power1 + (power2 - power1) * ratio
        
        return 1.5
    
    @classmethod
    def determine_heating_type(cls, env: ClimateEnvironment) -> HeatingType:
        latitude = env.latitude
        region_type = env.region_type
        
        if region_type == RegionType.NORTH:
            if latitude > 38:
                return HeatingType.CENTRAL_HEATING
            else:
                return HeatingType.AIR_CONDITIONER
        else:
            return HeatingType.AIR_CONDITIONER
    
    @classmethod
    def determine_cooling_type(cls, env: ClimateEnvironment) -> CoolingType:
        avg_temp = env.avg_temp
        
        if avg_temp > 35:
            return CoolingType.AIR_CONDITIONER
        elif avg_temp > 30:
            return CoolingType.AIR_CONDITIONER
        else:
            return CoolingType.FAN
    
    @classmethod
    def calculate_efficiency_factor(cls, env: ClimateEnvironment) -> float:
        avg_temp = env.avg_temp
        humidity = env.relative_humidity
        
        base_efficiency = 0.9
        
        if avg_temp < 0:
            temp_effect = 1.0 - (abs(avg_temp) / 40) * 0.15
        elif avg_temp > 35:
            temp_effect = 1.0 - ((avg_temp - 35) / 10) * 0.1
        else:
            temp_effect = 1.0
        
        if humidity > 70:
            humidity_effect = 1.0 - ((humidity - 70) / 30) * 0.1
        elif humidity < 30:
            humidity_effect = 1.0 - ((30 - humidity) / 30) * 0.05
        else:
            humidity_effect = 1.0
        
        return base_efficiency * temp_effect * humidity_effect


class DynamicEnergyProfileFactory:
    ELECTRICITY_PRICE_BY_REGION = {
        "north": {
            "base": 0.52,
            "peak": 0.85,
            "valley": 0.28
        },
        "south": {
            "base": 0.56,
            "peak": 0.90,
            "valley": 0.30
        }
    }
    
    GAS_PRICE_BY_REGION = {
        "north": 2.3,
        "south": 2.8
    }
    
    @classmethod
    def create_from_environment(cls, env: ClimateEnvironment) -> EnergyUsageProfile:
        heating_days = DynamicEnergyModel.calculate_heating_days(env)
        heating_hours = DynamicEnergyModel.calculate_heating_hours_per_day(env)
        heating_power = DynamicEnergyModel.calculate_heating_power(env)
        
        cooling_days = DynamicEnergyModel.calculate_cooling_days(env)
        cooling_hours = DynamicEnergyModel.calculate_cooling_hours_per_day(env)
        cooling_power = DynamicEnergyModel.calculate_cooling_power(env)
        
        heating_type = DynamicEnergyModel.determine_heating_type(env)
        cooling_type = DynamicEnergyModel.determine_cooling_type(env)
        
        efficiency_factor = DynamicEnergyModel.calculate_efficiency_factor(env)
        
        region_key = "north" if env.region_type == RegionType.NORTH else "south"
        electricity_price = cls.ELECTRICITY_PRICE_BY_REGION[region_key]["base"]
        gas_price = cls.GAS_PRICE_BY_REGION[region_key]
        
        return EnergyUsageProfile(
            heating_days_per_year=heating_days,
            heating_hours_per_day=heating_hours,
            heating_power_kw=heating_power,
            cooling_days_per_year=cooling_days,
            cooling_hours_per_day=cooling_hours,
            cooling_power_kw=cooling_power,
            electricity_price_per_kwh=electricity_price,
            gas_price_per_cubic_meter=gas_price,
            heating_type=heating_type,
            cooling_type=cooling_type,
            efficiency_factor=efficiency_factor,
            source_environment=env
        )
    
    @classmethod
    def create_from_location(cls,
                              location: GeoLocation,
                              season: Optional[Season] = None,
                              date_obj: Optional[date] = None) -> EnergyUsageProfile:
        env = ClimateEnvironmentFactory.create_from_location(location, season, date_obj)
        return cls.create_from_environment(env)
    
    @classmethod
    def create_annual_profile(cls, location: GeoLocation) -> Dict[Season, EnergyUsageProfile]:
        profiles = {}
        
        for season in Season:
            env = ClimateEnvironmentFactory.create_from_location(location, season)
            profiles[season] = cls.create_from_environment(env)
        
        return profiles


class DynamicEnergyCalculator:
    CENTRAL_HEATING_COST_PER_SQUARE_METER = 25.0
    AVG_APARTMENT_SIZE = 80
    
    @classmethod
    def calculate_heating_cost(cls, profile: EnergyUsageProfile, is_central_heating: bool = False) -> Dict[str, float]:
        if is_central_heating and profile.heating_type == HeatingType.CENTRAL_HEATING:
            annual_cost = cls.CENTRAL_HEATING_COST_PER_SQUARE_METER * cls.AVG_APARTMENT_SIZE
            return {
                "annual_cost": annual_cost,
                "monthly_avg": annual_cost / 4,
                "per_day": 0,
                "cost_type": "central_heating",
                "kwh_total": 0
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
            "kwh_total": round(heating_kwh, 2),
            "cost_type": "electric"
        }
    
    @classmethod
    def calculate_cooling_cost(cls, profile: EnergyUsageProfile) -> Dict[str, float]:
        if profile.cooling_type == CoolingType.FAN:
            cooling_power = profile.cooling_power_kw * 0.2
        else:
            cooling_power = profile.cooling_power_kw
        
        cooling_kwh = (
            profile.cooling_days_per_year *
            profile.cooling_hours_per_day *
            cooling_power /
            profile.efficiency_factor
        )
        
        annual_cost = cooling_kwh * profile.electricity_price_per_kwh
        
        return {
            "annual_cost": round(annual_cost, 2),
            "monthly_avg": round(annual_cost / 12, 2),
            "per_day": round(annual_cost / 365, 2),
            "kwh_total": round(cooling_kwh, 2)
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
                "electricity_price": profile.electricity_price_per_kwh,
                "efficiency_factor": profile.efficiency_factor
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
        
        insights = cls._generate_energy_insights(
            source_profile, target_profile, source_is_central_heating, target_is_central_heating
        )
        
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
            "insights": insights
        }
    
    @classmethod
    def _generate_change_description(cls,
                                       absolute_diff: float,
                                       percentage_diff: float,
                                       category: str) -> str:
        if abs(absolute_diff) < 10:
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
        
        source_env = source_profile.source_environment
        target_env = target_profile.source_environment
        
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
        elif cooling_day_diff < -30:
            insights.append({
                "type": "info",
                "title": "夏季更短",
                "message": f"目标地区制冷天数比原居住地少 {abs(cooling_day_diff)} 天，夏季更凉爽"
            })
        
        if source_env and target_env:
            temp_diff = target_env.avg_temp - source_env.avg_temp
            humidity_diff = target_env.relative_humidity - source_env.relative_humidity
            
            if abs(temp_diff) > 5:
                if temp_diff > 0:
                    insights.append({
                        "type": "climate",
                        "title": "气温上升",
                        "message": f"目标地区平均气温比原居住地高 {temp_diff:.1f}℃，注意防暑"
                    })
                else:
                    insights.append({
                        "type": "climate",
                        "title": "气温下降",
                        "message": f"目标地区平均气温比原居住地低 {abs(temp_diff):.1f}℃，注意保暖"
                    })
            
            if abs(humidity_diff) > 15:
                if humidity_diff > 0:
                    insights.append({
                        "type": "climate",
                        "title": "湿度增加",
                        "message": f"目标地区空气湿度比原居住地高 {humidity_diff:.0f}%，注意防霉"
                    })
                else:
                    insights.append({
                        "type": "climate",
                        "title": "湿度下降",
                        "message": f"目标地区空气湿度比原居住地低 {abs(humidity_diff):.0f}%，注意保湿"
                    })
        
        return insights
