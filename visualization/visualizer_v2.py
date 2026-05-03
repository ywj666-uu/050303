from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import logging
from dataclasses import dataclass

from visualization.data_models import (
    HeatmapData, RadarData, BarChartData, TableData,
    RegionalComparison, VisualizationRequest, ChartType
)
from visualization.themes import ThemeConfig, ThemeFactory, ThemeType
from visualization.chart_strategies import ChartStrategyFactory

from config.settings import STATIC_DIR


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Visualizer:
    def __init__(self, 
                 output_dir: Optional[Path] = None,
                 theme_name: str = "default"):
        self.output_dir = output_dir or (STATIC_DIR / "visualizations")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.theme = ThemeFactory.get_theme(theme_name)
        self.theme.apply_matplotlib_style()
        
        self._visualization_paths: Dict[str, str] = {}
    
    @property
    def visualization_paths(self) -> Dict[str, str]:
        return self._visualization_paths.copy()
    
    def render(self, request: VisualizationRequest) -> str:
        logger.info(f"Rendering chart: {request.chart_type.value} -> {request.output_filename}")
        
        strategy = self._get_strategy_for_chart_type(request.chart_type)
        output_path = self.output_dir / request.output_filename
        
        try:
            result = strategy.render(
                data=request.data,
                output_path=output_path,
                title=request.title,
                layout=request.layout,
                **request.extra_params
            )
            self._visualization_paths[request.output_filename] = result
            logger.info(f"Successfully rendered: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to render chart: {e}")
            raise
    
    def _get_strategy_for_chart_type(self, chart_type: ChartType):
        strategy_map = {
            ChartType.HEATMAP: 'folium_heatmap',
            ChartType.RADAR: 'plotly_radar',
            ChartType.BAR: 'matplotlib_bar',
            ChartType.TABLE: 'matplotlib_table',
        }
        
        strategy_key = strategy_map.get(chart_type)
        if not strategy_key:
            raise ValueError(f"No strategy available for chart type: {chart_type}")
        
        return ChartStrategyFactory.get_strategy(strategy_key, theme=self.theme)
    
    def create_sweet_salty_heatmap(self, heatmap_data: HeatmapData) -> str:
        request = VisualizationRequest(
            chart_type=ChartType.HEATMAP,
            data=heatmap_data,
            output_filename="sweet_salty_heatmap.html",
            title="甜咸偏好热力图",
            extra_params={
                'show_markers': True
            }
        )
        return self.render(request)
    
    def create_food_preference_radar(self, radar_data: RadarData) -> str:
        request = VisualizationRequest(
            chart_type=ChartType.RADAR,
            data=radar_data,
            output_filename="food_preference_radar.html",
            title="南北方饮食偏好雷达图",
            extra_params={
                'width': 800,
                'height': 600,
                'legend_x': 0.8,
                'legend_y': 1.1
            }
        )
        return self.render(request)
    
    def create_consumption_bar_chart(self, food_data: BarChartData, 
                                      clothing_data: BarChartData) -> str:
        strategy = ChartStrategyFactory.get_strategy('matplotlib_multi', theme=self.theme)
        output_path = self.output_dir / "consumption_comparison.png"
        
        subplot_configs = [
            {
                'type': 'bar',
                'comparison': food_data.comparison,
                'title': '食品购买偏好对比',
                'xlabel': '食品类型',
                'ylabel': '购买比例 (%)',
                'ylim': (0, 100),
                'xtick_rotation': 0,
                'show_values': True
            },
            {
                'type': 'bar',
                'comparison': clothing_data.comparison,
                'title': '服装消费偏好对比',
                'xlabel': '服装类型',
                'ylabel': '购买/使用比例 (%)',
                'ylim': (0, 100),
                'xtick_rotation': 45,
                'show_values': True
            }
        ]
        
        result = strategy.render(
            subplot_configs,
            output_path,
            nrows=1,
            ncols=2,
            figsize=self.theme.layout.figure_size_wide,
            suptitle='南北方电商消费习惯对比'
        )
        
        self._visualization_paths["consumption_comparison.png"] = result
        return result
    
    def create_heating_comparison_chart(self, 
                                         heating_method_data: RegionalComparison,
                                         cost_data: RegionalComparison,
                                         days_data: RegionalComparison,
                                         temp_data: RegionalComparison) -> str:
        strategy = ChartStrategyFactory.get_strategy('matplotlib_multi', theme=self.theme)
        output_path = self.output_dir / "heating_comparison.png"
        
        subplot_configs = [
            {
                'type': 'bar',
                'comparison': heating_method_data,
                'title': '取暖方式分布',
                'xlabel': '取暖方式',
                'ylabel': '使用比例',
                'ylim': (0, 1),
                'xtick_rotation': 45,
                'show_values': False
            },
            {
                'type': 'bar',
                'comparison': cost_data,
                'title': '冬季取暖费用对比',
                'ylabel': '取暖费用（元/季）',
                'show_values': True
            },
            {
                'type': 'bar',
                'comparison': days_data,
                'title': '供暖时长对比',
                'ylabel': '供暖天数',
                'show_values': True
            },
            {
                'type': 'temperature',
                'comparison': temp_data,
                'title': '冬季平均气温对比',
                'ylabel': '平均气温 (°C)',
                'show_values': True
            }
        ]
        
        result = strategy.render(
            subplot_configs,
            output_path,
            nrows=2,
            ncols=2,
            figsize=self.theme.layout.figure_size_large,
            suptitle='南北方冬季取暖方式与能耗差异分析'
        )
        
        self._visualization_paths["heating_comparison.png"] = result
        return result
    
    def create_energy_consumption_chart(self, heating_comparison: RegionalComparison,
                                         cooling_comparison: RegionalComparison) -> str:
        strategy = ChartStrategyFactory.get_strategy('plotly_subplot_bar', theme=self.theme)
        output_path = self.output_dir / "energy_consumption.html"
        
        subplot_data = [
            {
                'comparison': heating_comparison,
                'name': '取暖能耗',
                'y_title': '能耗 (kWh)',
                'text': [
                    f'{heating_comparison.north_values[0]} kWh',
                    f'{heating_comparison.south_values[0]} kWh'
                ]
            },
            {
                'comparison': cooling_comparison,
                'name': '制冷能耗',
                'y_title': '能耗 (kWh)',
                'text': [
                    f'{cooling_comparison.north_values[0]} kWh',
                    f'{cooling_comparison.south_values[0]} kWh'
                ]
            }
        ]
        
        result = strategy.render(
            subplot_data,
            output_path,
            rows=1,
            cols=2,
            subplot_titles=('取暖能耗对比', '制冷能耗对比'),
            main_title='南北方年能耗对比分析 (kWh)',
            height=500,
            width=1000
        )
        
        self._visualization_paths["energy_consumption.html"] = result
        return result
    
    def create_festival_comparison_chart(self, table_data: TableData,
                                          north_traditions: List[str],
                                          south_traditions: List[str]) -> str:
        strategy = ChartStrategyFactory.get_strategy('matplotlib_table', theme=self.theme)
        output_path = self.output_dir / "festival_comparison.png"
        
        additional_text = {
            '北方传统习俗': '、'.join(north_traditions),
            '南方传统习俗': '、'.join(south_traditions)
        }
        
        result = strategy.render(
            table_data,
            output_path,
            title='南北方春节习俗对比',
            bbox=[0, 0.4, 1, 0.5],
            scale_y=2,
            additional_text=additional_text
        )
        
        self._visualization_paths["festival_comparison.png"] = result
        return result
    
    def create_dialect_diversity_chart(self, diversity_data: BarChartData,
                                        north_dialects: List[str],
                                        south_dialects: List[str],
                                        explanation: str) -> str:
        strategy = ChartStrategyFactory.get_strategy('matplotlib_multi', theme=self.theme)
        output_path = self.output_dir / "dialect_diversity.png"
        
        subplot_configs = [
            {
                'type': 'bar',
                'comparison': diversity_data.comparison,
                'title': '方言多样性指数对比',
                'ylabel': '方言多样性指数',
                'ylim': (0, 1),
                'show_values': True
            }
        ]
        
        result = strategy.render(
            subplot_configs,
            output_path,
            nrows=1,
            ncols=2,
            figsize=self.theme.layout.figure_size_wide,
            suptitle='南北方言多样性对比'
        )
        
        import matplotlib.pyplot as plt
        import matplotlib
        matplotlib.use('Agg')
        
        fig = plt.gcf()
        ax2 = fig.add_subplot(122)
        ax2.axis('off')
        
        ax2.text(0.1, 0.8, '北方主要方言：', fontsize=12, fontweight='bold')
        for i, dialect in enumerate(north_dialects):
            ax2.text(0.15, 0.7 - i * 0.08, f'• {dialect}', fontsize=10)
        
        ax2.text(0.55, 0.8, '南方主要方言：', fontsize=12, fontweight='bold')
        for i, dialect in enumerate(south_dialects):
            ax2.text(0.6, 0.7 - i * 0.08, f'• {dialect}', fontsize=10)
        
        ax2.set_title('主要方言种类')
        
        fig.text(0.5, 0.02, explanation, ha='center', fontsize=10, style='italic')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=self.theme.layout.dpi, bbox_inches='tight')
        plt.close()
        
        self._visualization_paths["dialect_diversity.png"] = result
        return result
    
    def create_all_visualizations(self, 
                                   analysis_results: Dict[str, Any],
                                   ecommerce_data: List[Dict]) -> Dict[str, str]:
        logger.info("Starting visualization generation...")
        
        self._visualization_paths.clear()
        
        food_results = analysis_results.get("food", {})
        climate_results = analysis_results.get("climate", {})
        culture_results = analysis_results.get("culture", {})
        
        if "sweet_salty_preferences" in food_results:
            heatmap_dict = food_results["sweet_salty_preferences"].get("heatmap_ready_data", {})
            if heatmap_dict.get("points"):
                heatmap_data = HeatmapData.from_dict(heatmap_dict)
                self.create_sweet_salty_heatmap(heatmap_data)
        
        if "sweet_salty_preferences" in food_results:
            regional_summary = food_results["sweet_salty_preferences"].get("regional_summary", {})
            radar_data = RadarData.from_regional_summary(
                regional_summary,
                south_extra=[55, 75, 70, 65],
                north_extra=[35, 40, 45, 30]
            )
            self.create_food_preference_radar(radar_data)
        
        if ecommerce_data:
            south_data = next((d for d in ecommerce_data if d["region"] == "south"), None)
            north_data = next((d for d in ecommerce_data if d["region"] == "north"), None)
            
            if south_data and north_data:
                south_food = south_data.get("product_preferences", {}).get("food", {})
                north_food = north_data.get("product_preferences", {}).get("food", {})
                
                food_bar_data = BarChartData(
                    title='食品购买偏好对比',
                    x_label='食品类型',
                    y_label='购买比例 (%)',
                    comparison=RegionalComparison(
                        north_values=[
                            north_food.get("sweet_ratio", 0.45) * 100,
                            north_food.get("salty_ratio", 0.55) * 100,
                            north_food.get("spicy_ratio", 0.35) * 100,
                            north_food.get("light_ratio", 0.35) * 100
                        ],
                        south_values=[
                            south_food.get("sweet_ratio", 0.6) * 100,
                            south_food.get("salty_ratio", 0.3) * 100,
                            south_food.get("spicy_ratio", 0.55) * 100,
                            south_food.get("light_ratio", 0.7) * 100
                        ],
                        categories=['甜食', '咸食', '辣食', '清淡']
                    ),
                    y_lim=(0, 100)
                )
                
                south_clothing = south_data.get("product_preferences", {}).get("clothing", {})
                north_clothing = north_data.get("product_preferences", {}).get("clothing", {})
                
                clothing_bar_data = BarChartData(
                    title='服装消费偏好对比',
                    x_label='服装类型',
                    y_label='购买/使用比例 (%)',
                    comparison=RegionalComparison(
                        north_values=[
                            north_clothing.get("summer_clothing_ratio", 0.45) * 100,
                            north_clothing.get("winter_clothing_ratio", 0.55) * 100,
                            north_clothing.get("light_jacket_usage", 0.6) * 100,
                            north_clothing.get("down_jacket_usage", 0.9) * 100
                        ],
                        south_values=[
                            south_clothing.get("summer_clothing_ratio", 0.6) * 100,
                            south_clothing.get("winter_clothing_ratio", 0.4) * 100,
                            south_clothing.get("light_jacket_usage", 0.85) * 100,
                            south_clothing.get("down_jacket_usage", 0.5) * 100
                        ],
                        categories=['夏装', '冬装', '轻薄外套', '羽绒服']
                    ),
                    y_lim=(0, 100)
                )
                
                self.create_consumption_bar_chart(food_bar_data, clothing_bar_data)
        
        if "heating_methods" in climate_results:
            heating_data = climate_results["heating_methods"]
            regional = heating_data.get("regional_comparison", {})
            
            north = regional.get("north", {})
            south = regional.get("south", {})
            
            heating_method_comp = RegionalComparison(
                north_values=[0.85, 0.10, 0.05, 0.0],
                south_values=[0.0, 0.0, 0.35, 0.65],
                categories=['集中供暖', '壁挂炉', '电暖器', '空调制热']
            )
            
            cost_comp = RegionalComparison(
                north_values=[north.get("avg_heating_cost_per_season", 2500)],
                south_values=[south.get("avg_heating_cost_per_season", 500)],
                categories=['北方', '南方']
            )
            
            days_comp = RegionalComparison(
                north_values=[north.get("heating_days", 120)],
                south_values=[south.get("heating_days", 0)],
                categories=['北方', '南方']
            )
            
            temp_comp = RegionalComparison(
                north_values=[north.get("avg_winter_temp", -5)],
                south_values=[south.get("avg_winter_temp", 10)],
                categories=['北方', '南方']
            )
            
            self.create_heating_comparison_chart(
                heating_method_comp, cost_comp, days_comp, temp_comp
            )
        
        if "energy_consumption" in climate_results:
            energy_data = climate_results["energy_consumption"]
            annual = energy_data.get("annual_comparison", {})
            
            heating_comp = RegionalComparison(
                north_values=[annual.get("north_total_heating_energy", 4000)],
                south_values=[annual.get("south_total_heating_energy", 300)],
                categories=['北方', '南方']
            )
            
            cooling_comp = RegionalComparison(
                north_values=[annual.get("north_total_cooling_energy", 900)],
                south_values=[annual.get("south_total_cooling_energy", 3600)],
                categories=['北方', '南方']
            )
            
            self.create_energy_consumption_chart(heating_comp, cooling_comp)
        
        if "festival_traditions" in culture_results:
            festival = culture_results["festival_traditions"]
            spring = festival.get("spring_festival", {})
            
            comparison_dict = {
                '小年日期': {
                    '北方': spring.get("north", {}).get("xiaonian_date", "未知"),
                    '南方': spring.get("south", {}).get("xiaonian_date", "未知")
                },
                '主食': {
                    '北方': '饺子',
                    '南方': '汤圆/年糕'
                },
                '特色活动': {
                    '北方': '包饺子守岁',
                    '南方': '逛花市、舞狮'
                }
            }
            
            table_data = TableData.from_comparison_dict(comparison_dict)
            
            north_traditions = spring.get("north", {}).get("key_traditions", [])
            south_traditions = spring.get("south", {}).get("key_traditions", [])
            
            self.create_festival_comparison_chart(table_data, north_traditions, south_traditions)
        
        if "dialect_usage" in culture_results:
            dialect = culture_results["dialect_usage"]
            diversity = dialect.get("dialect_diversity_index", {})
            regional = dialect.get("regional_dialect_types", {})
            
            diversity_data = BarChartData(
                title='方言多样性指数对比',
                x_label='区域',
                y_label='方言多样性指数',
                comparison=RegionalComparison(
                    north_values=[diversity.get("north", 0.3)],
                    south_values=[diversity.get("south", 0.8)],
                    categories=['北方', '南方']
                ),
                y_lim=(0, 1)
            )
            
            north_dialects = regional.get("north", {}).get("major_dialects", [])
            south_dialects = regional.get("south", {}).get("major_dialects", [])
            explanation = diversity.get("explanation", "")
            
            self.create_dialect_diversity_chart(
                diversity_data, north_dialects, south_dialects, explanation
            )
        
        logger.info(f"Generated {len(self._visualization_paths)} visualizations")
        return self._visualization_paths.copy()
