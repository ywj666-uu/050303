from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Any, Optional
from enum import Enum
import matplotlib.pyplot as plt
import matplotlib
from config.settings import VISUALIZATION_CONFIG


class ThemeType(Enum):
    LIGHT = "light"
    DARK = "dark"
    BLUE = "blue"
    ORANGE = "orange"


@dataclass
class ColorPalette:
    north: str = "#4e79a7"
    south: str = "#f28e2c"
    neutral: str = "#59a14f"
    accent: str = "#e15759"
    background: str = "#ffffff"
    text: str = "#333333"
    grid: str = "#e0e0e0"
    
    gradient_north_south: Dict[float, str] = field(default_factory=lambda: {
        0.0: '#4e79a7',
        0.5: '#e15759',
        1.0: '#f28e2c'
    })
    
    sequential: List[str] = field(default_factory=lambda: [
        '#4e79a7', '#f28e2c', '#e15759', '#76b7b2', 
        '#59a14f', '#edc949', '#af7aa1', '#ff9da7', '#9c755f'
    ])
    
    diverging: List[str] = field(default_factory=lambda: [
        '#4e79a7', '#86a8c9', '#bfd7e6', '#f2d2a1', '#f28e2c'
    ])
    
    @property
    def north_rgba(self) -> str:
        return self._hex_to_rgba(self.north, 0.3)
    
    @property
    def south_rgba(self) -> str:
        return self._hex_to_rgba(self.south, 0.3)
    
    @staticmethod
    def _hex_to_rgba(hex_color: str, alpha: float) -> str:
        hex_color = hex_color.lstrip('#')
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return f'rgba({r}, {g}, {b}, {alpha})'


@dataclass
class FontConfig:
    family: str = "SimHei, Microsoft YaHei, Arial Unicode MS, sans-serif"
    title_size: int = 16
    axis_label_size: int = 12
    tick_label_size: int = 10
    legend_size: int = 11
    annotation_size: int = 10
    suptitle_size: int = 18
    
    weight_title: str = "bold"
    weight_normal: str = "normal"


@dataclass
class LayoutConfig:
    figure_size: Tuple[float, float] = (12, 8)
    figure_size_wide: Tuple[float, float] = (14, 6)
    figure_size_large: Tuple[float, float] = (16, 10)
    dpi: int = 100
    tight_layout: bool = True
    bbox_inches: str = "tight"
    pad: float = 3.0
    wspace: float = 0.25
    hspace: float = 0.35


@dataclass
class MapConfig:
    center: Tuple[float, float] = (35.8617, 104.1954)
    zoom: int = 4
    tiles: str = "CartoDB Positron"
    heatmap_radius: int = 25
    heatmap_blur: int = 15
    heatmap_min_opacity: float = 0.3
    heatmap_max_opacity: float = 0.8
    marker_radius: int = 10
    marker_weight: int = 2
    marker_fill_opacity: float = 0.7


@dataclass
class ThemeConfig:
    name: str = "default"
    colors: ColorPalette = field(default_factory=ColorPalette)
    fonts: FontConfig = field(default_factory=FontConfig)
    layout: LayoutConfig = field(default_factory=LayoutConfig)
    map_settings: MapConfig = field(default_factory=MapConfig)
    
    style: str = "seaborn-v0_8-whitegrid"
    unicode_minus: bool = True
    
    def apply_matplotlib_style(self):
        plt.style.use(self.style)
        
        plt.rcParams['font.sans-serif'] = self.fonts.family.split(', ')
        plt.rcParams['axes.unicode_minus'] = self.unicode_minus
        
        plt.rcParams['figure.dpi'] = self.layout.dpi
        plt.rcParams['figure.figsize'] = self.layout.figure_size
        
        plt.rcParams['axes.titlesize'] = self.fonts.title_size
        plt.rcParams['axes.labelsize'] = self.fonts.axis_label_size
        plt.rcParams['xtick.labelsize'] = self.fonts.tick_label_size
        plt.rcParams['ytick.labelsize'] = self.fonts.tick_label_size
        plt.rcParams['legend.fontsize'] = self.fonts.legend_size
        plt.rcParams['figure.titlesize'] = self.fonts.suptitle_size


class ThemeFactory:
    _themes: Dict[str, ThemeConfig] = {}
    
    @classmethod
    def get_default_theme(cls) -> ThemeConfig:
        if "default" not in cls._themes:
            cls._themes["default"] = ThemeConfig(
                name="default",
                colors=ColorPalette(
                    north=VISUALIZATION_CONFIG["colors"]["north"],
                    south=VISUALIZATION_CONFIG["colors"]["south"],
                    neutral=VISUALIZATION_CONFIG["colors"]["neutral"]
                ),
                layout=LayoutConfig(
                    figure_size=tuple(VISUALIZATION_CONFIG["figure_size"]),
                    dpi=VISUALIZATION_CONFIG["dpi"]
                )
            )
        return cls._themes["default"]
    
    @classmethod
    def get_dark_theme(cls) -> ThemeConfig:
        if "dark" not in cls._themes:
            cls._themes["dark"] = ThemeConfig(
                name="dark",
                colors=ColorPalette(
                    north="#6b9dc5",
                    south="#f5a95f",
                    neutral="#7bc877",
                    background="#1a1a2e",
                    text="#e0e0e0",
                    grid="#333355"
                ),
                style="dark_background"
            )
        return cls._themes["dark"]
    
    @classmethod
    def get_blue_theme(cls) -> ThemeConfig:
        if "blue" not in cls._themes:
            cls._themes["blue"] = ThemeConfig(
                name="blue",
                colors=ColorPalette(
                    north="#1f77b4",
                    south="#aec7e8",
                    neutral="#2ca02c"
                )
            )
        return cls._themes["blue"]
    
    @classmethod
    def get_orange_theme(cls) -> ThemeConfig:
        if "orange" not in cls._themes:
            cls._themes["orange"] = ThemeConfig(
                name="orange",
                colors=ColorPalette(
                    north="#ff7f0e",
                    south="#ffbb78",
                    neutral="#98df8a"
                )
            )
        return cls._themes["orange"]
    
    @classmethod
    def get_theme(cls, theme_name: str) -> ThemeConfig:
        theme_map = {
            "default": cls.get_default_theme,
            "dark": cls.get_dark_theme,
            "blue": cls.get_blue_theme,
            "orange": cls.get_orange_theme
        }
        
        getter = theme_map.get(theme_name.lower(), cls.get_default_theme)
        return getter()
    
    @classmethod
    def register_custom_theme(cls, name: str, theme: ThemeConfig):
        cls._themes[name.lower()] = theme
