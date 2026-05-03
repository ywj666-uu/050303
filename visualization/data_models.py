from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
import pandas as pd


class RegionType(Enum):
    NORTH = "north"
    SOUTH = "south"


class ChartType(Enum):
    BAR = "bar"
    HEATMAP = "heatmap"
    RADAR = "radar"
    TABLE = "table"
    SCATTER = "scatter"
    LINE = "line"
    PIE = "pie"


@dataclass
class RegionalComparison:
    north_values: List[float]
    south_values: List[float]
    categories: List[str]
    north_labels: Optional[List[str]] = None
    south_labels: Optional[List[str]] = None
    
    def to_dataframe(self) -> pd.DataFrame:
        return pd.DataFrame({
            'category': self.categories,
            'north': self.north_values,
            'south': self.south_values
        })
    
    def get_max_value(self) -> float:
        return max(max(self.north_values), max(self.south_values))
    
    def get_min_value(self) -> float:
        return min(min(self.north_values), min(self.south_values))


@dataclass
class HeatmapPoint:
    lat: float
    lng: float
    value: float
    weight: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_list(self) -> List[float]:
        return [self.lat, self.lng, self.value * self.weight]


@dataclass
class HeatmapData:
    points: List[HeatmapPoint]
    metric_name: str
    center: Tuple[float, float] = (35.8617, 104.1954)
    zoom: int = 4
    gradient: Dict[float, str] = field(default_factory=lambda: {
        0.0: '#4e79a7',
        0.5: '#e15759',
        1.0: '#f28e2c'
    })
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'HeatmapData':
        points_data = data.get("points", [])
        points = [
            HeatmapPoint(
                lat=p["lat"],
                lng=p["lng"],
                value=p.get("sweet_ratio", 0.5) - p.get("salty_ratio", 0.5) + 1,
                weight=p.get("weight", 1.0),
                metadata=p
            )
            for p in points_data
        ]
        
        return cls(
            points=points,
            metric_name=data.get("metric", "value"),
            gradient=data.get("gradient", cls.__dataclass_fields__['gradient'].default)
        )
    
    def to_heatmap_weights(self) -> List[List[float]]:
        return [p.to_list() for p in self.points]


@dataclass
class RadarData:
    categories: List[str]
    north_values: List[float]
    south_values: List[float]
    range_min: float = 0.0
    range_max: float = 100.0
    north_name: str = "北方"
    south_name: str = "南方"
    
    def __post_init__(self):
        if len(self.categories) != len(self.north_values):
            raise ValueError("categories length must match north_values length")
        if len(self.categories) != len(self.south_values):
            raise ValueError("categories length must match south_values length")
    
    @classmethod
    def from_regional_summary(cls, summary: Dict[str, Any], 
                               categories: Optional[List[str]] = None,
                               north_extra: Optional[List[float]] = None,
                               south_extra: Optional[List[float]] = None) -> 'RadarData':
        default_categories = ['甜食偏好', '咸食偏好', '辣食偏好', '清淡偏好', '夜宵需求', '下午茶需求']
        
        if categories is None:
            categories = default_categories
        
        south_data = summary.get("south", {})
        north_data = summary.get("north", {})
        
        base_south = [
            south_data.get("sweet_ratio_avg", 0.7) * 100,
            south_data.get("salty_ratio_avg", 0.3) * 100,
        ]
        
        base_north = [
            north_data.get("sweet_ratio_avg", 0.45) * 100,
            north_data.get("salty_ratio_avg", 0.55) * 100,
        ]
        
        if south_extra:
            base_south.extend(south_extra)
        if north_extra:
            base_north.extend(north_extra)
        
        while len(base_south) < len(categories):
            base_south.append(50.0)
        while len(base_north) < len(categories):
            base_north.append(50.0)
        
        return cls(
            categories=categories[:len(base_south)],
            north_values=base_north[:len(categories)],
            south_values=base_south[:len(categories)]
        )


@dataclass
class BarChartData:
    title: str
    x_label: str
    y_label: str
    comparison: RegionalComparison
    y_lim: Optional[Tuple[float, float]] = None
    show_values: bool = True
    value_format: str = "{:.0f}"
    
    @classmethod
    def from_simple_dict(cls, title: str, x_label: str, y_label: str,
                         north_dict: Dict[str, float],
                         south_dict: Dict[str, float],
                         y_lim: Optional[Tuple[float, float]] = None) -> 'BarChartData':
        categories = list(north_dict.keys())
        north_values = [north_dict[k] for k in categories]
        south_values = [south_dict[k] for k in categories]
        
        return cls(
            title=title,
            x_label=x_label,
            y_label=y_label,
            comparison=RegionalComparison(
                north_values=north_values,
                south_values=south_values,
                categories=categories
            ),
            y_lim=y_lim
        )


@dataclass
class TableData:
    headers: List[str]
    rows: List[List[Any]]
    title: str = ""
    row_colors: Optional[List[str]] = None
    
    @classmethod
    def from_comparison_dict(cls, data: Dict[str, Dict[str, Any]], 
                              title: str = "") -> 'TableData':
        headers = ['对比项', '北方', '南方']
        rows = []
        for key, value in data.items():
            rows.append([key, value.get('北方', '-'), value.get('南方', '-')])
        
        return cls(
            headers=headers,
            rows=rows,
            title=title
        )


@dataclass
class SubplotLayout:
    nrows: int
    ncols: int
    figsize: Tuple[float, float] = (14, 10)
    suptitle: str = ""
    sharex: bool = False
    sharey: bool = False


@dataclass
class VisualizationRequest:
    chart_type: ChartType
    data: Any
    output_filename: str
    title: str = ""
    layout: Optional[SubplotLayout] = None
    extra_params: Dict[str, Any] = field(default_factory=dict)
