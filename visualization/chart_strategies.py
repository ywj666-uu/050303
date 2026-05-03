from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import folium
from folium.plugins import HeatMap, MarkerCluster
from plotly import graph_objects as go
from plotly.offline import plot
from plotly.subplots import make_subplots

from visualization.data_models import (
    HeatmapData, RadarData, BarChartData, TableData, 
    RegionalComparison, HeatmapPoint, ChartType
)
from visualization.themes import ThemeConfig, ThemeFactory


class BaseChartStrategy(ABC):
    def __init__(self, theme: Optional[ThemeConfig] = None):
        self.theme = theme or ThemeFactory.get_default_theme()
        self.theme.apply_matplotlib_style()
    
    @abstractmethod
    def render(self, data: Any, output_path: Path, **kwargs) -> str:
        pass
    
    @abstractmethod
    def validate_data(self, data: Any) -> bool:
        pass


class MatplotlibBarStrategy(BaseChartStrategy):
    def render(self, data: BarChartData, output_path: Path, **kwargs) -> str:
        if not self.validate_data(data):
            raise ValueError("Invalid bar chart data")
        
        fig, ax = plt.subplots(figsize=self.theme.layout.figure_size_wide)
        
        comparison = data.comparison
        x = np.arange(len(comparison.categories))
        width = kwargs.get('bar_width', 0.35)
        
        bars_north = ax.bar(
            x - width/2, 
            comparison.north_values, 
            width, 
            label='北方',
            color=self.theme.colors.north, 
            alpha=0.8
        )
        bars_south = ax.bar(
            x + width/2, 
            comparison.south_values, 
            width, 
            label='南方',
            color=self.theme.colors.south, 
            alpha=0.8
        )
        
        ax.set_xlabel(data.x_label, fontsize=self.theme.fonts.axis_label_size)
        ax.set_ylabel(data.y_label, fontsize=self.theme.fonts.axis_label_size)
        ax.set_title(data.title, fontsize=self.theme.fonts.title_size, fontweight=self.theme.fonts.weight_title)
        ax.set_xticks(x)
        ax.set_xticklabels(comparison.categories, rotation=kwargs.get('xtick_rotation', 0))
        ax.legend(fontsize=self.theme.fonts.legend_size)
        
        if data.y_lim:
            ax.set_ylim(data.y_lim)
        
        if data.show_values:
            self._add_value_labels(ax, bars_north, bars_south, data.value_format)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.theme.layout.dpi, bbox_inches=self.theme.layout.bbox_inches)
        plt.close()
        
        return str(output_path)
    
    def validate_data(self, data: Any) -> bool:
        if not isinstance(data, BarChartData):
            return False
        comparison = data.comparison
        return (len(comparison.categories) == len(comparison.north_values) == 
                len(comparison.south_values))
    
    def _add_value_labels(self, ax, bars_north, bars_south, value_format: str):
        for bars in [bars_north, bars_south]:
            for bar in bars:
                height = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width()/2.,
                    height,
                    value_format.format(height),
                    ha='center', va='bottom',
                    fontsize=self.theme.fonts.annotation_size
                )


class MatplotlibMultiSubplotStrategy(BaseChartStrategy):
    def render(self, subplot_configs: List[Dict], output_path: Path, **kwargs) -> str:
        nrows = kwargs.get('nrows', 2)
        ncols = kwargs.get('ncols', 2)
        figsize = kwargs.get('figsize', self.theme.layout.figure_size_large)
        suptitle = kwargs.get('suptitle', '')
        
        fig, axes = plt.subplots(nrows, ncols, figsize=figsize)
        if suptitle:
            fig.suptitle(
                suptitle, 
                fontsize=self.theme.fonts.suptitle_size, 
                fontweight=self.theme.fonts.weight_title
            )
        
        axes_flat = axes.flatten() if nrows * ncols > 1 else [axes]
        
        for i, config in enumerate(subplot_configs):
            if i >= len(axes_flat):
                break
            self._render_single_subplot(axes_flat[i], config)
        
        plt.tight_layout(rect=[0, 0, 1, 0.96] if suptitle else None)
        plt.savefig(output_path, dpi=self.theme.layout.dpi, bbox_inches=self.theme.layout.bbox_inches)
        plt.close()
        
        return str(output_path)
    
    def validate_data(self, data: Any) -> bool:
        return isinstance(data, list) and len(data) > 0
    
    def _render_single_subplot(self, ax, config: Dict):
        chart_type = config.get('type', 'bar')
        comparison = config.get('comparison')
        
        if not comparison:
            return
        
        if chart_type == 'bar':
            self._render_bar_subplot(ax, comparison, config)
        elif chart_type == 'horizontal_bar':
            self._render_horizontal_bar_subplot(ax, comparison, config)
        elif chart_type == 'temperature':
            self._render_temperature_bar(ax, comparison, config)
        
        ax.set_title(config.get('title', ''), fontsize=self.theme.fonts.title_size)
        ax.set_xlabel(config.get('xlabel', ''), fontsize=self.theme.fonts.axis_label_size)
        ax.set_ylabel(config.get('ylabel', ''), fontsize=self.theme.fonts.axis_label_size)
        
        if config.get('show_legend', True):
            ax.legend(fontsize=self.theme.fonts.legend_size)
        
        if config.get('ylim'):
            ax.set_ylim(config['ylim'])
    
    def _render_bar_subplot(self, ax, comparison: RegionalComparison, config: Dict):
        x = np.arange(len(comparison.categories))
        width = config.get('bar_width', 0.35)
        
        ax.bar(
            x - width/2, comparison.north_values, width,
            label='北方', color=self.theme.colors.north, alpha=0.8
        )
        ax.bar(
            x + width/2, comparison.south_values, width,
            label='南方', color=self.theme.colors.south, alpha=0.8
        )
        
        ax.set_xticks(x)
        ax.set_xticklabels(comparison.categories, rotation=config.get('xtick_rotation', 45))
        
        if config.get('show_values', False):
            self._add_bar_values(ax, comparison, width)
    
    def _render_horizontal_bar_subplot(self, ax, comparison: RegionalComparison, config: Dict):
        y = np.arange(len(comparison.categories))
        height = config.get('bar_height', 0.35)
        
        ax.barh(
            y - height/2, comparison.north_values, height,
            label='北方', color=self.theme.colors.north, alpha=0.8
        )
        ax.barh(
            y + height/2, comparison.south_values, height,
            label='南方', color=self.theme.colors.south, alpha=0.8
        )
        
        ax.set_yticks(y)
        ax.set_yticklabels(comparison.categories)
    
    def _render_temperature_bar(self, ax, comparison: RegionalComparison, config: Dict):
        bars = ax.bar(
            comparison.categories,
            comparison.north_values + comparison.south_values,
            color=[self.theme.colors.north, self.theme.colors.south],
            alpha=0.8
        )
        
        ax.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width()/2.,
                height + (1 if height > 0 else -1.5),
                f'{height:.1f}°C',
                ha='center', 
                va='bottom' if height > 0 else 'top',
                fontsize=self.theme.fonts.annotation_size
            )
    
    def _add_bar_values(self, ax, comparison: RegionalComparison, width: float):
        x = np.arange(len(comparison.categories))
        
        for i, (nv, sv) in enumerate(zip(comparison.north_values, comparison.south_values)):
            ax.text(
                x[i] - width/2, nv,
                f'{nv:.0f}' if nv >= 1 else f'{nv:.1f}',
                ha='center', va='bottom',
                fontsize=self.theme.fonts.annotation_size
            )
            ax.text(
                x[i] + width/2, sv,
                f'{sv:.0f}' if sv >= 1 else f'{sv:.1f}',
                ha='center', va='bottom',
                fontsize=self.theme.fonts.annotation_size
            )


class MatplotlibTableStrategy(BaseChartStrategy):
    def render(self, data: TableData, output_path: Path, **kwargs) -> str:
        if not self.validate_data(data):
            raise ValueError("Invalid table data")
        
        fig, ax = plt.subplots(figsize=self.theme.layout.figure_size_wide)
        ax.axis('off')
        
        if data.title:
            ax.set_title(
                data.title, 
                fontsize=self.theme.fonts.title_size, 
                fontweight=self.theme.fonts.weight_title,
                pad=20
            )
        
        table_data = [data.headers] + data.rows
        
        row_colors = self._generate_row_colors(len(data.rows))
        
        table = ax.table(
            cellText=table_data,
            cellColours=row_colors,
            cellLoc='center',
            loc='center',
            bbox=kwargs.get('bbox', [0, 0.3, 1, 0.6])
        )
        
        table.auto_set_font_size(False)
        table.set_fontsize(self.theme.fonts.tick_label_size + 2)
        table.scale(1, kwargs.get('scale_y', 2))
        
        if kwargs.get('additional_text'):
            for i, (label, text) in enumerate(kwargs['additional_text'].items()):
                y_pos = 0.25 - i * 0.08
                ax.text(
                    0.5, y_pos, f'{label}：{text}',
                    fontsize=self.theme.fonts.axis_label_size,
                    ha='center', transform=ax.transAxes,
                    wrap=True
                )
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.theme.layout.dpi, bbox_inches=self.theme.layout.bbox_inches)
        plt.close()
        
        return str(output_path)
    
    def validate_data(self, data: Any) -> bool:
        return isinstance(data, TableData) and len(data.headers) > 0 and len(data.rows) > 0
    
    def _generate_row_colors(self, num_rows: int) -> List[List[str]]:
        colors = [
            ['#f0f0f0', self.theme.colors.north, self.theme.colors.south]
        ]
        for _ in range(num_rows):
            colors.append(['white', '#e8f4f8', '#fff5e6'])
        return colors


class PlotlyRadarStrategy(BaseChartStrategy):
    def render(self, data: RadarData, output_path: Path, **kwargs) -> str:
        if not self.validate_data(data):
            raise ValueError("Invalid radar data")
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=data.south_values,
            theta=data.categories,
            fill='toself',
            name=data.south_name,
            line=dict(color=self.theme.colors.south),
            fillcolor=self.theme.colors.south_rgba
        ))
        
        fig.add_trace(go.Scatterpolar(
            r=data.north_values,
            theta=data.categories,
            fill='toself',
            name=data.north_name,
            line=dict(color=self.theme.colors.north),
            fillcolor=self.theme.colors.north_rgba
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[data.range_min, data.range_max],
                    tickfont=dict(size=self.theme.fonts.tick_label_size)
                ),
                angularaxis=dict(
                    tickfont=dict(size=self.theme.fonts.axis_label_size)
                )
            ),
            showlegend=True,
            legend=dict(
                x=kwargs.get('legend_x', 0.8),
                y=kwargs.get('legend_y', 1.1),
                font=dict(size=self.theme.fonts.legend_size)
            ),
            title=dict(
                text=kwargs.get('title', '南北方对比雷达图'),
                x=0.5,
                font=dict(size=self.theme.fonts.title_size)
            ),
            width=kwargs.get('width', 800),
            height=kwargs.get('height', 600)
        )
        
        plot(fig, filename=str(output_path), auto_open=False)
        
        return str(output_path)
    
    def validate_data(self, data: Any) -> bool:
        return isinstance(data, RadarData)


class PlotlySubplotBarStrategy(BaseChartStrategy):
    def render(self, subplot_data: List[Dict], output_path: Path, **kwargs) -> str:
        rows = kwargs.get('rows', 1)
        cols = kwargs.get('cols', 2)
        subplot_titles = kwargs.get('subplot_titles', [])
        main_title = kwargs.get('main_title', '')
        
        fig = make_subplots(
            rows=rows, cols=cols,
            subplot_titles=subplot_titles,
            specs=[[{"type": "bar"} for _ in range(cols)] for _ in range(rows)]
        )
        
        for i, data_dict in enumerate(subplot_data):
            row = (i // cols) + 1
            col = (i % cols) + 1
            
            comparison = data_dict.get('comparison')
            if not comparison:
                continue
            
            fig.add_trace(
                go.Bar(
                    x=['北方', '南方'],
                    y=[comparison.north_values[0], comparison.south_values[0]],
                    marker_color=[self.theme.colors.north, self.theme.colors.south],
                    name=data_dict.get('name', f'图表{i+1}'),
                    text=data_dict.get('text', []),
                    textposition='auto'
                ),
                row=row, col=col
            )
            
            y_title = data_dict.get('y_title', '')
            fig.update_yaxes(title_text=y_title, row=row, col=col)
        
        fig.update_layout(
            title=dict(
                text=main_title,
                x=0.5,
                font=dict(size=self.theme.fonts.title_size)
            ),
            showlegend=False,
            height=kwargs.get('height', 500),
            width=kwargs.get('width', 1000)
        )
        
        plot(fig, filename=str(output_path), auto_open=False)
        
        return str(output_path)
    
    def validate_data(self, data: Any) -> bool:
        return isinstance(data, list) and len(data) > 0


class FoliumHeatmapStrategy(BaseChartStrategy):
    def render(self, data: HeatmapData, output_path: Path, **kwargs) -> str:
        if not self.validate_data(data):
            raise ValueError("Invalid heatmap data")
        
        m = folium.Map(
            location=data.center,
            zoom_start=data.zoom,
            tiles=self.theme.map_settings.tiles
        )
        
        heatmap_weights = data.to_heatmap_weights()
        
        HeatMap(
            heatmap_weights,
            min_opacity=self.theme.map_settings.heatmap_min_opacity,
            max_opacity=self.theme.map_settings.heatmap_max_opacity,
            radius=self.theme.map_settings.heatmap_radius,
            blur=self.theme.map_settings.heatmap_blur,
            gradient=data.gradient
        ).add_to(m)
        
        if kwargs.get('show_markers', True):
            self._add_city_markers(m, data)
        
        m.save(str(output_path))
        
        return str(output_path)
    
    def validate_data(self, data: Any) -> bool:
        return isinstance(data, HeatmapData) and len(data.points) > 0
    
    def _add_city_markers(self, m: folium.Map, data: HeatmapData):
        marker_cluster = MarkerCluster().add_to(m)
        
        for point in data.points:
            metadata = point.metadata
            city = metadata.get("city", "未知城市")
            region = metadata.get("region", "unknown")
            
            color = self.theme.colors.south if region == "south" else self.theme.colors.north
            sweet_ratio = metadata.get("sweet_ratio", 0.5)
            salty_ratio = metadata.get("salty_ratio", 0.5)
            preference = "偏甜" if sweet_ratio > salty_ratio else "偏咸"
            
            popup_html = self._generate_popup_html(metadata, city, region, sweet_ratio, salty_ratio, preference)
            
            folium.CircleMarker(
                location=[point.lat, point.lng],
                radius=self.theme.map_settings.marker_radius,
                popup=folium.Popup(popup_html, max_width=300),
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=self.theme.map_settings.marker_fill_opacity,
                weight=self.theme.map_settings.marker_weight
            ).add_to(marker_cluster)
    
    def _generate_popup_html(self, metadata: Dict, city: str, region: str, 
                              sweet_ratio: float, salty_ratio: float, preference: str) -> str:
        region_cn = "南方" if region == "south" else "北方"
        return f"""
        <div style="font-family: Arial, sans-serif; padding: 8px; min-width: 200px;">
            <h4 style="margin: 0 0 10px 0; color: {self.theme.colors.south if region == 'south' else self.theme.colors.north};">
                {city}
            </h4>
            <table style="width: 100%; border-collapse: collapse;">
                <tr>
                    <td style="padding: 4px; border-bottom: 1px solid #eee;"><strong>区域：</strong></td>
                    <td style="padding: 4px; border-bottom: 1px solid #eee;">{region_cn}</td>
                </tr>
                <tr>
                    <td style="padding: 4px; border-bottom: 1px solid #eee;"><strong>甜食偏好：</strong></td>
                    <td style="padding: 4px; border-bottom: 1px solid #eee; color: {self.theme.colors.south};">
                        {sweet_ratio*100:.1f}%
                    </td>
                </tr>
                <tr>
                    <td style="padding: 4px; border-bottom: 1px solid #eee;"><strong>咸食偏好：</strong></td>
                    <td style="padding: 4px; border-bottom: 1px solid #eee; color: {self.theme.colors.north};">
                        {salty_ratio*100:.1f}%
                    </td>
                </tr>
                <tr>
                    <td style="padding: 4px;"><strong>总体倾向：</strong></td>
                    <td style="padding: 4px; font-weight: bold;">{preference}</td>
                </tr>
            </table>
        </div>
        """


class ChartStrategyFactory:
    _strategies: Dict[str, type] = {}
    
    @classmethod
    def register(cls, chart_type: str, strategy_class: type):
        cls._strategies[chart_type.lower()] = strategy_class
    
    @classmethod
    def get_strategy(cls, chart_type: str, theme: Optional[ThemeConfig] = None) -> BaseChartStrategy:
        strategy_class = cls._strategies.get(chart_type.lower())
        if not strategy_class:
            raise ValueError(f"Unknown chart type: {chart_type}")
        return strategy_class(theme=theme)


ChartStrategyFactory.register('matplotlib_bar', MatplotlibBarStrategy)
ChartStrategyFactory.register('matplotlib_multi', MatplotlibMultiSubplotStrategy)
ChartStrategyFactory.register('matplotlib_table', MatplotlibTableStrategy)
ChartStrategyFactory.register('plotly_radar', PlotlyRadarStrategy)
ChartStrategyFactory.register('plotly_subplot_bar', PlotlySubplotBarStrategy)
ChartStrategyFactory.register('folium_heatmap', FoliumHeatmapStrategy)
