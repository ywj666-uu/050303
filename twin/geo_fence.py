from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union
from enum import Enum
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable
import logging
import json
from pathlib import Path

from config.settings import (
    PROVINCES_SOUTH, PROVINCES_NORTH,
    CITIES_SOUTH, CITIES_NORTH
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RegionType(Enum):
    NORTH = "north"
    SOUTH = "south"
    UNKNOWN = "unknown"
    BORDER = "border"


class ClimateZone(Enum):
    SUBTROPICAL = "subtropical"
    TEMPERATE = "temperate"
    COLD_TEMPERATE = "cold_temperate"
    PLATEAU = "plateau"


@dataclass
class GeoCoordinate:
    lat: float
    lng: float
    
    def to_tuple(self) -> Tuple[float, float]:
        return (self.lat, self.lng)
    
    def to_list(self) -> List[float]:
        return [self.lat, self.lng]
    
    def distance_to(self, other: 'GeoCoordinate') -> float:
        from math import radians, cos, sin, asin, sqrt
        
        lat1, lon1 = radians(self.lat), radians(self.lng)
        lat2, lon2 = radians(other.lat), radians(other.lng)
        
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        r = 6371
        
        return c * r


@dataclass
class GeoLocation:
    coordinate: GeoCoordinate
    address: str
    city: str
    province: str
    country: str = "中国"
    region_type: RegionType = RegionType.UNKNOWN
    climate_zone: ClimateZone = ClimateZone.TEMPERATE
    
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_south(self) -> bool:
        return self.region_type == RegionType.SOUTH
    
    @property
    def is_north(self) -> bool:
        return self.region_type == RegionType.NORTH
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "coordinate": {"lat": self.coordinate.lat, "lng": self.coordinate.lng},
            "address": self.address,
            "city": self.city,
            "province": self.province,
            "country": self.country,
            "region_type": self.region_type.value,
            "climate_zone": self.climate_zone.value,
            "metadata": self.metadata
        }


class GeoFenceEngine:
    QINLING_HUAIHE_LINE_LAT = 33.5
    
    PROVINCE_REGION_MAP: Dict[str, RegionType] = {}
    CITY_REGION_MAP: Dict[str, RegionType] = {}
    
    CITY_COORDINATES: Dict[str, GeoCoordinate] = {
        "北京": GeoCoordinate(39.9042, 116.4074),
        "上海": GeoCoordinate(31.2304, 121.4737),
        "广州": GeoCoordinate(23.1291, 113.2644),
        "深圳": GeoCoordinate(22.5431, 114.0579),
        "成都": GeoCoordinate(30.5728, 104.0668),
        "重庆": GeoCoordinate(29.4316, 106.9123),
        "杭州": GeoCoordinate(30.2741, 120.1551),
        "南京": GeoCoordinate(32.0603, 118.7969),
        "武汉": GeoCoordinate(30.5928, 114.3055),
        "西安": GeoCoordinate(34.3416, 108.9398),
        "天津": GeoCoordinate(39.0842, 117.2009),
        "苏州": GeoCoordinate(31.2989, 120.5853),
        "长沙": GeoCoordinate(28.2282, 112.9388),
        "郑州": GeoCoordinate(34.7466, 113.6254),
        "东莞": GeoCoordinate(23.0207, 113.7518),
        "青岛": GeoCoordinate(36.0671, 120.3826),
        "沈阳": GeoCoordinate(41.8057, 123.4315),
        "宁波": GeoCoordinate(29.8683, 121.5440),
        "昆明": GeoCoordinate(25.0389, 102.7183),
        "大连": GeoCoordinate(38.9140, 121.6147),
        "厦门": GeoCoordinate(24.4798, 118.0894),
        "济南": GeoCoordinate(36.6512, 117.1201),
        "哈尔滨": GeoCoordinate(45.8038, 126.5350),
        "福州": GeoCoordinate(26.0745, 119.2965),
        "长春": GeoCoordinate(43.8171, 125.3235),
        "石家庄": GeoCoordinate(38.0428, 114.5149),
        "合肥": GeoCoordinate(31.8206, 117.2272),
        "南昌": GeoCoordinate(28.6820, 115.8579),
        "南宁": GeoCoordinate(22.8170, 108.3665),
        "贵阳": GeoCoordinate(26.6470, 106.6302),
        "兰州": GeoCoordinate(36.0611, 103.8343),
        "太原": GeoCoordinate(37.8706, 112.5489),
        "海口": GeoCoordinate(20.0440, 110.1999),
        "呼和浩特": GeoCoordinate(40.8414, 111.7519),
        "乌鲁木齐": GeoCoordinate(43.8256, 87.6168),
        "西宁": GeoCoordinate(36.6171, 101.7782),
        "银川": GeoCoordinate(38.4872, 106.2309),
        "三亚": GeoCoordinate(18.2528, 109.5120),
    }
    
    @classmethod
    def _init_region_maps(cls):
        if cls.PROVINCE_REGION_MAP:
            return
        
        for province in PROVINCES_SOUTH:
            cls.PROVINCE_REGION_MAP[province] = RegionType.SOUTH
        
        for province in PROVINCES_NORTH:
            cls.PROVINCE_REGION_MAP[province] = RegionType.NORTH
        
        for city in CITIES_SOUTH:
            cls.CITY_REGION_MAP[city] = RegionType.SOUTH
        
        for city in CITIES_NORTH:
            cls.CITY_REGION_MAP[city] = RegionType.NORTH
    
    def __init__(self, use_geocoding: bool = True):
        self._init_region_maps()
        self.use_geocoding = use_geocoding
        self._geolocator: Optional[Nominatim] = None
        self._location_cache: Dict[str, GeoLocation] = {}
        self._load_cache_from_file()
    
    @property
    def geolocator(self) -> Nominatim:
        if self._geolocator is None and self.use_geocoding:
            self._geolocator = Nominatim(user_agent="north_south_geo_engine")
        return self._geolocator
    
    def geocode(self, query: str) -> Optional[GeoLocation]:
        if not self.use_geocoding or not self.geolocator:
            return self._geocode_from_cache(query)
        
        if query in self._location_cache:
            logger.info(f"Using cached location for: {query}")
            return self._location_cache[query]
        
        try:
            location = self.geolocator.geocode(
                query, 
                exactly_one=True,
                timeout=10,
                country_codes="cn"
            )
            
            if not location:
                return self._geocode_from_cache(query)
            
            geo_coord = GeoCoordinate(location.latitude, location.longitude)
            address_parts = self._parse_address(location.address)
            
            region_type = self.determine_region(
                city=address_parts.get("city", ""),
                province=address_parts.get("province", ""),
                coordinate=geo_coord
            )
            
            climate_zone = self._determine_climate_zone(geo_coord, region_type)
            
            geo_location = GeoLocation(
                coordinate=geo_coord,
                address=location.address,
                city=address_parts.get("city", query),
                province=address_parts.get("province", ""),
                region_type=region_type,
                climate_zone=climate_zone,
                metadata={
                    "raw_address": location.address,
                    "geocoding_source": "nominatim"
                }
            )
            
            self._location_cache[query] = geo_location
            self._save_cache_to_file()
            
            return geo_location
            
        except (GeocoderTimedOut, GeocoderUnavailable) as e:
            logger.warning(f"Geocoding service unavailable: {e}")
            return self._geocode_from_cache(query)
        except Exception as e:
            logger.error(f"Geocoding error: {e}")
            return self._geocode_from_cache(query)
    
    def _geocode_from_cache(self, query: str) -> Optional[GeoLocation]:
        query_lower = query.strip()
        
        for city_name, coord in self.CITY_COORDINATES.items():
            if query_lower in city_name or city_name in query_lower:
                region_type = self.CITY_REGION_MAP.get(city_name, RegionType.UNKNOWN)
                climate_zone = self._determine_climate_zone(coord, region_type)
                
                return GeoLocation(
                    coordinate=coord,
                    address=f"{city_name}, 中国",
                    city=city_name,
                    province=self._get_province_for_city(city_name),
                    region_type=region_type,
                    climate_zone=climate_zone,
                    metadata={"geocoding_source": "internal_cache"}
                )
        
        for province_name, region_type in self.PROVINCE_REGION_MAP.items():
            if query_lower in province_name or province_name in query_lower:
                coord = self._get_province_capital_coordinate(province_name)
                climate_zone = self._determine_climate_zone(coord, region_type)
                
                return GeoLocation(
                    coordinate=coord,
                    address=f"{province_name}, 中国",
                    city=self._get_province_capital(province_name),
                    province=province_name,
                    region_type=region_type,
                    climate_zone=climate_zone,
                    metadata={"geocoding_source": "internal_cache"}
                )
        
        return None
    
    def reverse_geocode(self, coordinate: GeoCoordinate) -> Optional[GeoLocation]:
        if not self.use_geocoding or not self.geolocator:
            return self._reverse_geocode_from_coordinate(coordinate)
        
        cache_key = f"{coordinate.lat:.4f},{coordinate.lng:.4f}"
        if cache_key in self._location_cache:
            return self._location_cache[cache_key]
        
        try:
            location = self.geolocator.reverse(
                f"{coordinate.lat}, {coordinate.lng}",
                exactly_one=True,
                timeout=10
            )
            
            if not location:
                return self._reverse_geocode_from_coordinate(coordinate)
            
            address_parts = self._parse_address(location.address)
            region_type = self.determine_region(
                city=address_parts.get("city", ""),
                province=address_parts.get("province", ""),
                coordinate=coordinate
            )
            
            climate_zone = self._determine_climate_zone(coordinate, region_type)
            
            geo_location = GeoLocation(
                coordinate=coordinate,
                address=location.address,
                city=address_parts.get("city", "未知城市"),
                province=address_parts.get("province", ""),
                region_type=region_type,
                climate_zone=climate_zone,
                metadata={
                    "raw_address": location.address,
                    "geocoding_source": "nominatim_reverse"
                }
            )
            
            self._location_cache[cache_key] = geo_location
            return geo_location
            
        except Exception as e:
            logger.error(f"Reverse geocoding error: {e}")
            return self._reverse_geocode_from_coordinate(coordinate)
    
    def _reverse_geocode_from_coordinate(self, coordinate: GeoCoordinate) -> GeoLocation:
        region_type = self.determine_region_by_latitude(coordinate.lat)
        
        nearest_city = self._find_nearest_city(coordinate)
        climate_zone = self._determine_climate_zone(coordinate, region_type)
        
        return GeoLocation(
            coordinate=coordinate,
            address=f"{nearest_city}附近",
            city=nearest_city,
            province=self._get_province_for_city(nearest_city),
            region_type=region_type,
            climate_zone=climate_zone,
            metadata={"geocoding_source": "coordinate_estimation"}
        )
    
    def determine_region(self, 
                         city: str = "",
                         province: str = "",
                         coordinate: Optional[GeoCoordinate] = None) -> RegionType:
        if province:
            for prov_name, region in self.PROVINCE_REGION_MAP.items():
                if province in prov_name or prov_name in province:
                    return region
        
        if city:
            for city_name, region in self.CITY_REGION_MAP.items():
                if city in city_name or city_name in city:
                    return region
        
        if coordinate:
            return self.determine_region_by_latitude(coordinate.lat)
        
        return RegionType.UNKNOWN
    
    def determine_region_by_latitude(self, latitude: float) -> RegionType:
        if latitude > self.QINLING_HUAIHE_LINE_LAT + 1:
            return RegionType.NORTH
        elif latitude < self.QINLING_HUAIHE_LINE_LAT - 1:
            return RegionType.SOUTH
        else:
            return RegionType.BORDER
    
    def get_region_boundary_info(self) -> Dict[str, Any]:
        return {
            "boundary_name": "秦岭-淮河线",
            "approx_latitude": self.QINLING_HUAIHE_LINE_LAT,
            "significance": [
                "1月0℃等温线",
                "800mm年等降水量线",
                "亚热带与暖温带分界线",
                "湿润区与半湿润区分界线",
                "南方与北方地理分界线"
            ],
            "border_cities": ["信阳", "南阳", "襄阳", "十堰", "汉中"]
        }
    
    def _parse_address(self, full_address: str) -> Dict[str, str]:
        parts = full_address.split(',')
        result = {"province": "", "city": "", "district": ""}
        
        for part in parts:
            part = part.strip()
            if "省" in part:
                result["province"] = part
            elif "市" in part and "直辖市" not in part:
                result["city"] = part
            elif "区" in part or "县" in part:
                result["district"] = part
        
        if not result["city"] and "北京" in full_address:
            result["city"] = "北京市"
            result["province"] = "北京市"
        elif not result["city"] and "上海" in full_address:
            result["city"] = "上海市"
            result["province"] = "上海市"
        elif not result["city"] and "天津" in full_address:
            result["city"] = "天津市"
            result["province"] = "天津市"
        elif not result["city"] and "重庆" in full_address:
            result["city"] = "重庆市"
            result["province"] = "重庆市"
        
        return result
    
    def _determine_climate_zone(self, coordinate: GeoCoordinate, region_type: RegionType) -> ClimateZone:
        lat = coordinate.lat
        
        if lat > 40:
            return ClimateZone.COLD_TEMPERATE
        elif lat > self.QINLING_HUAIHE_LINE_LAT:
            return ClimateZone.TEMPERATE
        else:
            return ClimateZone.SUBTROPICAL
    
    def _find_nearest_city(self, coordinate: GeoCoordinate) -> str:
        min_distance = float('inf')
        nearest_city = "未知城市"
        
        for city_name, city_coord in self.CITY_COORDINATES.items():
            distance = coordinate.distance_to(city_coord)
            if distance < min_distance:
                min_distance = distance
                nearest_city = city_name
        
        return nearest_city
    
    def _get_province_for_city(self, city: str) -> str:
        province_map = {
            "北京": "北京市", "上海": "上海市", "广州": "广东省", "深圳": "广东省",
            "成都": "四川省", "重庆": "重庆市", "杭州": "浙江省", "南京": "江苏省",
            "武汉": "湖北省", "西安": "陕西省", "天津": "天津市", "苏州": "江苏省",
            "长沙": "湖南省", "郑州": "河南省", "东莞": "广东省", "青岛": "山东省",
            "沈阳": "辽宁省", "宁波": "浙江省", "昆明": "云南省", "大连": "辽宁省",
            "厦门": "福建省", "济南": "山东省", "哈尔滨": "黑龙江省", "福州": "福建省",
            "长春": "吉林省", "石家庄": "河北省", "合肥": "安徽省", "南昌": "江西省",
            "南宁": "广西壮族自治区", "贵阳": "贵州省", "兰州": "甘肃省", "太原": "山西省",
            "海口": "海南省", "呼和浩特": "内蒙古自治区", "乌鲁木齐": "新疆维吾尔自治区",
            "西宁": "青海省", "银川": "宁夏回族自治区", "三亚": "海南省"
        }
        return province_map.get(city, "")
    
    def _get_province_capital(self, province: str) -> str:
        capital_map = {
            "广东省": "广州", "四川省": "成都", "浙江省": "杭州", "江苏省": "南京",
            "湖北省": "武汉", "陕西省": "西安", "湖南省": "长沙", "河南省": "郑州",
            "山东省": "济南", "辽宁省": "沈阳", "云南省": "昆明", "福建省": "福州",
            "黑龙江省": "哈尔滨", "吉林省": "长春", "河北省": "石家庄", "安徽省": "合肥",
            "江西省": "南昌", "广西壮族自治区": "南宁", "贵州省": "贵阳", "甘肃省": "兰州",
            "山西省": "太原", "海南省": "海口", "内蒙古自治区": "呼和浩特",
            "新疆维吾尔自治区": "乌鲁木齐", "青海省": "西宁", "宁夏回族自治区": "银川",
            "北京市": "北京", "上海市": "上海", "天津市": "天津", "重庆市": "重庆"
        }
        return capital_map.get(province, "")
    
    def _get_province_capital_coordinate(self, province: str) -> GeoCoordinate:
        capital = self._get_province_capital(province)
        return self.CITY_COORDINATES.get(capital, GeoCoordinate(35.8617, 104.1954))
    
    def _load_cache_from_file(self):
        cache_file = Path("data/geo_cache.json")
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                    for key, data in cache_data.items():
                        coord = GeoCoordinate(data["coordinate"]["lat"], data["coordinate"]["lng"])
                        region_type = RegionType(data.get("region_type", "unknown"))
                        climate_zone = ClimateZone(data.get("climate_zone", "temperate"))
                        
                        self._location_cache[key] = GeoLocation(
                            coordinate=coord,
                            address=data.get("address", ""),
                            city=data.get("city", ""),
                            province=data.get("province", ""),
                            region_type=region_type,
                            climate_zone=climate_zone,
                            metadata=data.get("metadata", {})
                        )
            except Exception as e:
                logger.warning(f"Failed to load geo cache: {e}")
    
    def _save_cache_to_file(self):
        cache_file = Path("data/geo_cache.json")
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            cache_data = {}
            for key, location in self._location_cache.items():
                cache_data[key] = location.to_dict()
            
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"Failed to save geo cache: {e}")


class GeoFenceSimulator:
    def __init__(self, geo_engine: GeoFenceEngine):
        self.geo_engine = geo_engine
    
    def simulate_region_transition(self, 
                                    source_location: GeoLocation,
                                    target_location: GeoLocation) -> Dict[str, Any]:
        source_region = source_location.region_type.value
        target_region = target_location.region_type.value
        
        is_crossing = source_region != target_region
        
        transition_data = {
            "source": source_location.to_dict(),
            "target": target_location.to_dict(),
            "source_region": source_region,
            "target_region": target_region,
            "is_crossing_boundary": is_crossing,
            "crossing_direction": self._get_crossing_direction(source_region, target_region),
            "distance_km": source_location.coordinate.distance_to(target_location.coordinate),
            "boundary_info": self.geo_engine.get_region_boundary_info() if is_crossing else None
        }
        
        return transition_data
    
    def _get_crossing_direction(self, source: str, target: str) -> str:
        if source == "south" and target == "north":
            return "south_to_north"
        elif source == "north" and target == "south":
            return "north_to_south"
        else:
            return "same_region"
    
    def get_nearby_cities(self, location: GeoLocation, radius_km: float = 200) -> List[Dict[str, Any]]:
        nearby = []
        
        for city_name, coord in GeoFenceEngine.CITY_COORDINATES.items():
            distance = location.coordinate.distance_to(coord)
            if distance <= radius_km:
                region_type = GeoFenceEngine.CITY_REGION_MAP.get(city_name, RegionType.UNKNOWN)
                nearby.append({
                    "city": city_name,
                    "distance_km": round(distance, 2),
                    "region": region_type.value,
                    "coordinate": {"lat": coord.lat, "lng": coord.lng}
                })
        
        nearby.sort(key=lambda x: x["distance_km"])
        return nearby
