from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union, Callable
from enum import Enum
from datetime import datetime, date, timedelta
from abc import ABC, abstractmethod
import json
import logging
from pathlib import Path

from twin.geo_fence import RegionType, GeoLocation

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TimeResolution(Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    SEASONAL = "seasonal"


class Season(Enum):
    SPRING = "spring"
    SUMMER = "summer"
    AUTUMN = "autumn"
    WINTER = "winter"


class TrendDirection(Enum):
    INCREASING = "increasing"
    DECREASING = "decreasing"
    STABLE = "stable"
    FLUCTUATING = "fluctuating"


@dataclass
class TemporalDataPoint:
    timestamp: datetime
    value: float
    region: RegionType = RegionType.UNKNOWN
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat() if isinstance(self.timestamp, datetime) else self.timestamp,
            "value": self.value,
            "region": self.region.value,
            "metadata": self.metadata
        }


@dataclass
class SpatioTemporalData:
    data_id: str
    metric_name: str
    metric_description: str = ""
    
    time_resolution: TimeResolution = TimeResolution.MONTHLY
    data_points: List[TemporalDataPoint] = field(default_factory=list)
    
    north_baseline: float = 0.0
    south_baseline: float = 0.0
    
    source: str = "simulated"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    
    def add_data_point(self, point: TemporalDataPoint):
        self.data_points.append(point)
        
        if not self.start_date or point.timestamp < self.start_date:
            self.start_date = point.timestamp
        if not self.end_date or point.timestamp > self.end_date:
            self.end_date = point.timestamp
    
    def get_north_data(self) -> List[TemporalDataPoint]:
        return [p for p in self.data_points if p.region == RegionType.NORTH]
    
    def get_south_data(self) -> List[TemporalDataPoint]:
        return [p for p in self.data_points if p.region == RegionType.SOUTH]
    
    def get_trend(self, region: RegionType) -> TrendDirection:
        region_points = [p for p in self.data_points if p.region == region]
        if len(region_points) < 2:
            return TrendDirection.STABLE
        
        region_points.sort(key=lambda p: p.timestamp)
        
        values = [p.value for p in region_points]
        
        increases = 0
        decreases = 0
        for i in range(1, len(values)):
            if values[i] > values[i-1]:
                increases += 1
            elif values[i] < values[i-1]:
                decreases += 1
        
        if increases > decreases * 2:
            return TrendDirection.INCREASING
        elif decreases > increases * 2:
            return TrendDirection.DECREASING
        elif abs(increases - decreases) <= min(increases, decreases) * 0.3:
            return TrendDirection.STABLE
        else:
            return TrendDirection.FLUCTUATING
    
    def calculate_gap(self, timestamp: Optional[datetime] = None) -> float:
        if timestamp:
            north_points = [p for p in self.get_north_data() if p.timestamp == timestamp]
            south_points = [p for p in self.get_south_data() if p.timestamp == timestamp]
            
            if north_points and south_points:
                return north_points[0].value - south_points[0].value
        
        north_values = [p.value for p in self.get_north_data()]
        south_values = [p.value for p in self.get_south_data()]
        
        if not north_values or not south_values:
            return 0.0
        
        return sum(north_values) / len(north_values) - sum(south_values) / len(south_values)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "data_id": self.data_id,
            "metric_name": self.metric_name,
            "metric_description": self.metric_description,
            "time_resolution": self.time_resolution.value,
            "data_points": [p.to_dict() for p in self.data_points],
            "north_baseline": self.north_baseline,
            "south_baseline": self.south_baseline,
            "source": self.source,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "north_trend": self.get_trend(RegionType.NORTH).value,
            "south_trend": self.get_trend(RegionType.SOUTH).value,
            "current_gap": self.calculate_gap()
        }


class SpatioTemporalDataStore:
    def __init__(self):
        self._datasets: Dict[str, SpatioTemporalData] = {}
        self._load_default_datasets()
    
    def _load_default_datasets(self):
        self._create_heating_cost_dataset()
        self._create_cooling_cost_dataset()
        self._create_food_preference_dataset()
        self._create_clothing_consumption_dataset()
    
    def _create_heating_cost_dataset(self):
        data = SpatioTemporalData(
            data_id="heating_cost_2020_2025",
            metric_name="冬季取暖费用",
            metric_description="南北方冬季取暖费用的年度变化趋势",
            time_resolution=TimeResolution.YEARLY,
            north_baseline=2500,
            south_baseline=500,
            source="simulated"
        )
        
        base_date = datetime(2020, 1, 1)
        
        for year_offset in range(6):
            current_date = base_date + timedelta(days=365 * year_offset)
            year_factor = 1.0 + year_offset * 0.03
            
            north_value = 2500 * year_factor + random_variation(100)
            south_value = 500 * year_factor + random_variation(30)
            
            data.add_data_point(TemporalDataPoint(
                timestamp=current_date,
                value=north_value,
                region=RegionType.NORTH,
                metadata={"year": 2020 + year_offset}
            ))
            
            data.add_data_point(TemporalDataPoint(
                timestamp=current_date,
                value=south_value,
                region=RegionType.SOUTH,
                metadata={"year": 2020 + year_offset}
            ))
        
        self._datasets[data.data_id] = data
    
    def _create_cooling_cost_dataset(self):
        data = SpatioTemporalData(
            data_id="cooling_cost_2020_2025",
            metric_name="夏季制冷费用",
            metric_description="南北方夏季制冷费用的年度变化趋势",
            time_resolution=TimeResolution.YEARLY,
            north_baseline=900,
            south_baseline=3600,
            source="simulated"
        )
        
        base_date = datetime(2020, 1, 1)
        
        for year_offset in range(6):
            current_date = base_date + timedelta(days=365 * year_offset)
            year_factor = 1.0 + year_offset * 0.05
            
            north_value = 900 * year_factor + random_variation(50)
            south_value = 3600 * year_factor + random_variation(150)
            
            data.add_data_point(TemporalDataPoint(
                timestamp=current_date,
                value=north_value,
                region=RegionType.NORTH,
                metadata={"year": 2020 + year_offset}
            ))
            
            data.add_data_point(TemporalDataPoint(
                timestamp=current_date,
                value=south_value,
                region=RegionType.SOUTH,
                metadata={"year": 2020 + year_offset}
            ))
        
        self._datasets[data.data_id] = data
    
    def _create_food_preference_dataset(self):
        data = SpatioTemporalData(
            data_id="food_sweet_preference_2010_2025",
            metric_name="甜食偏好指数",
            metric_description="南北方甜食偏好的演变趋势（0-100）",
            time_resolution=TimeResolution.YEARLY,
            north_baseline=45,
            south_baseline=75,
            source="simulated"
        )
        
        base_date = datetime(2010, 1, 1)
        
        for year_offset in range(16):
            current_date = base_date + timedelta(days=365 * year_offset)
            convergence_factor = min(year_offset * 0.008, 0.1)
            
            north_value = 45 + convergence_factor * 30 + random_variation(2)
            south_value = 75 - convergence_factor * 20 + random_variation(2)
            
            data.add_data_point(TemporalDataPoint(
                timestamp=current_date,
                value=min(max(north_value, 0), 100),
                region=RegionType.NORTH,
                metadata={"year": 2010 + year_offset}
            ))
            
            data.add_data_point(TemporalDataPoint(
                timestamp=current_date,
                value=min(max(south_value, 0), 100),
                region=RegionType.SOUTH,
                metadata={"year": 2010 + year_offset}
            ))
        
        self._datasets[data.data_id] = data
    
    def _create_clothing_consumption_dataset(self):
        data = SpatioTemporalData(
            data_id="winter_clothing_ratio_2015_2025",
            metric_name="冬装消费占比",
            metric_description="南北方冬季服装消费占全年服装消费的比例",
            time_resolution=TimeResolution.YEARLY,
            north_baseline=0.55,
            south_baseline=0.40,
            source="simulated"
        )
        
        base_date = datetime(2015, 1, 1)
        
        for year_offset in range(11):
            current_date = base_date + timedelta(days=365 * year_offset)
            climate_factor = 0.98 + year_offset * 0.002
            
            north_value = min(0.55 * climate_factor + random_variation(0.02), 0.7)
            south_value = max(0.40 * climate_factor + random_variation(0.02), 0.25)
            
            data.add_data_point(TemporalDataPoint(
                timestamp=current_date,
                value=north_value,
                region=RegionType.NORTH,
                metadata={"year": 2015 + year_offset}
            ))
            
            data.add_data_point(TemporalDataPoint(
                timestamp=current_date,
                value=south_value,
                region=RegionType.SOUTH,
                metadata={"year": 2015 + year_offset}
            ))
        
        self._datasets[data.data_id] = data
    
    def get_dataset(self, data_id: str) -> Optional[SpatioTemporalData]:
        return self._datasets.get(data_id)
    
    def list_datasets(self) -> List[Dict[str, Any]]:
        return [
            {
                "data_id": dataset.data_id,
                "metric_name": dataset.metric_name,
                "metric_description": dataset.metric_description,
                "time_resolution": dataset.time_resolution.value,
                "start_year": dataset.start_date.year if dataset.start_date else None,
                "end_year": dataset.end_date.year if dataset.end_date else None,
                "north_trend": dataset.get_trend(RegionType.NORTH).value,
                "south_trend": dataset.get_trend(RegionType.SOUTH).value,
                "current_gap": dataset.calculate_gap()
            }
            for dataset in self._datasets.values()
        ]
    
    def add_dataset(self, dataset: SpatioTemporalData):
        self._datasets[dataset.data_id] = dataset
    
    def get_convergence_analysis(self, data_id: str) -> Dict[str, Any]:
        dataset = self.get_dataset(data_id)
        if not dataset:
            return {"error": f"Dataset not found: {data_id}"}
        
        north_data = dataset.get_north_data()
        south_data = dataset.get_south_data()
        
        if not north_data or not south_data:
            return {"error": "Insufficient data for analysis"}
        
        north_data.sort(key=lambda p: p.timestamp)
        south_data.sort(key=lambda p: p.timestamp)
        
        if len(north_data) < 2 or len(south_data) < 2:
            return {"error": "Need at least 2 data points for trend analysis"}
        
        earliest_gap = abs(north_data[0].value - south_data[0].value)
        latest_gap = abs(north_data[-1].value - south_data[-1].value)
        
        gap_reduction = earliest_gap - latest_gap
        is_converging = gap_reduction > 0
        
        convergence_rate = (gap_reduction / earliest_gap * 100) if earliest_gap > 0 else 0
        
        years_span = (north_data[-1].timestamp - north_data[0].timestamp).days / 365.25
        annual_convergence_rate = convergence_rate / years_span if years_span > 0 else 0
        
        return {
            "data_id": data_id,
            "metric_name": dataset.metric_name,
            "analysis": {
                "earliest_gap": round(earliest_gap, 2),
                "latest_gap": round(latest_gap, 2),
                "gap_reduction": round(gap_reduction, 2),
                "convergence_rate_percent": round(convergence_rate, 2),
                "annual_convergence_rate_percent": round(annual_convergence_rate, 2),
                "is_converging": is_converging,
                "years_analyzed": round(years_span, 1)
            },
            "insights": self._generate_convergence_insights(
                data_id, is_converging, convergence_rate, annual_convergence_rate
            )
        }
    
    def _generate_convergence_insights(self,
                                         data_id: str,
                                         is_converging: bool,
                                         convergence_rate: float,
                                         annual_rate: float) -> List[str]:
        insights = []
        
        if "sweet" in data_id or "food" in data_id:
            if is_converging:
                insights.append(f"南北方甜食偏好正在逐渐趋同，年均融合速度约 {annual_rate:.2f}%")
                insights.append("这可能与人口流动、互联网传播、连锁餐饮扩张有关")
            else:
                insights.append("南北方甜食偏好差异仍在维持或扩大")
                insights.append("地域饮食文化传统仍然具有较强的稳定性")
        
        elif "heating" in data_id or "cooling" in data_id:
            if is_converging:
                insights.append("南北方能耗成本正在逐渐接近")
                insights.append("这可能与气候变化、能源价格调整、生活方式变化有关")
            else:
                insights.append("南北方气候导致的能耗差异仍然显著")
                insights.append("北方冬季取暖、南方夏季制冷的结构性差异难以改变")
        
        elif "clothing" in data_id:
            if is_converging:
                insights.append("南北方服装消费结构正在融合")
                insights.append("快时尚品牌的全国扩张可能是主要驱动因素")
            else:
                insights.append("气候因素对服装消费的影响仍然明显")
        
        if convergence_rate > 10:
            insights.append("融合速度较快，可能预示着文化同质化趋势")
        elif convergence_rate > 0:
            insights.append("融合正在缓慢发生，文化演变是一个长期过程")
        
        return insights


def random_variation(magnitude: float) -> float:
    import random
    return (random.random() - 0.5) * 2 * magnitude


class SpatioTemporalVisualizer:
    @staticmethod
    def prepare_chartjs_data(dataset: SpatioTemporalData) -> Dict[str, Any]:
        north_data = dataset.get_north_data()
        south_data = dataset.get_south_data()
        
        north_data.sort(key=lambda p: p.timestamp)
        south_data.sort(key=lambda p: p.timestamp)
        
        labels = []
        north_values = []
        south_values = []
        
        all_timestamps = sorted(set([p.timestamp for p in north_data + south_data]))
        
        for ts in all_timestamps:
            if dataset.time_resolution == TimeResolution.YEARLY:
                labels.append(str(ts.year))
            else:
                labels.append(ts.strftime("%Y-%m"))
            
            north_point = next((p for p in north_data if p.timestamp == ts), None)
            south_point = next((p for p in south_data if p.timestamp == ts), None)
            
            north_values.append(north_point.value if north_point else None)
            south_values.append(south_point.value if south_point else None)
        
        return {
            "labels": labels,
            "datasets": [
                {
                    "label": "北方",
                    "data": north_values,
                    "borderColor": "#4e79a7",
                    "backgroundColor": "rgba(78, 121, 167, 0.1)",
                    "tension": 0.4,
                    "fill": True
                },
                {
                    "label": "南方",
                    "data": south_values,
                    "borderColor": "#f28e2c",
                    "backgroundColor": "rgba(242, 142, 44, 0.1)",
                    "tension": 0.4,
                    "fill": True
                }
            ],
            "metadata": {
                "metric_name": dataset.metric_name,
                "metric_description": dataset.metric_description,
                "time_resolution": dataset.time_resolution.value,
                "north_trend": dataset.get_trend(RegionType.NORTH).value,
                "south_trend": dataset.get_trend(RegionType.SOUTH).value,
                "current_gap": dataset.calculate_gap()
            }
        }
