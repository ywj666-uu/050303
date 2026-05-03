import json
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import seaborn as sns
import folium
from folium.plugins import HeatMap, MarkerCluster
from plotly import graph_objects as go
from plotly.offline import plot
from plotly.subplots import make_subplots

from config.settings import RESULTS_DIR, STATIC_DIR, VISUALIZATION_CONFIG, MAP_CENTER, MAP_ZOOM


class Visualizer:
    def __init__(self):
        self.output_dir = STATIC_DIR / "visualizations"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.colors = VISUALIZATION_CONFIG["colors"]
        self.figure_size = VISUALIZATION_CONFIG["figure_size"]
        self.dpi = VISUALIZATION_CONFIG["dpi"]
        
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False
        plt.style.use('seaborn-v0_8-whitegrid')

    def create_sweet_salty_heatmap(self, heatmap_data: Dict[str, Any]) -> str:
        print("Creating sweet/salty preference heatmap...")
        
        m = folium.Map(
            location=MAP_CENTER,
            zoom_start=MAP_ZOOM,
            tiles='CartoDB Positron'
        )
        
        points = heatmap_data.get("points", [])
        if not points:
            return ""
        
        heatmap_weights = []
        for point in points:
            sweet_ratio = point.get("sweet_ratio", 0.5)
            salty_ratio = point.get("salty_ratio", 0.5)
            weight = point.get("weight", 1000)
            
            heatmap_weights.append([
                point["lat"],
                point["lng"],
                weight * (sweet_ratio - salty_ratio + 1)
            ])
        
        HeatMap(
            heatmap_weights,
            min_opacity=0.3,
            max_opacity=0.8,
            radius=25,
            blur=15,
            gradient={
                0.0: '#4e79a7',
                0.5: '#e15759',
                1.0: '#f28e2c'
            }
        ).add_to(m)
        
        marker_cluster = MarkerCluster().add_to(m)
        
        for point in points:
            sweet_ratio = point.get("sweet_ratio", 0.5)
            salty_ratio = point.get("salty_ratio", 0.5)
            region = point.get("region", "unknown")
            
            color = self.colors["south"] if region == "south" else self.colors["north"]
            preference = "偏甜" if sweet_ratio > salty_ratio else "偏咸"
            
            popup_html = f"""
            <div style="font-family: Arial, sans-serif; padding: 5px;">
                <h4 style="margin: 0 0 8px 0;">{point['city']}</h4>
                <p style="margin: 4px 0;"><strong>区域：</strong>{'南方' if region == 'south' else '北方'}</p>
                <p style="margin: 4px 0;"><strong>甜食偏好：</strong>{sweet_ratio*100:.1f}%</p>
                <p style="margin: 4px 0;"><strong>咸食偏好：</strong>{salty_ratio*100:.1f}%</p>
                <p style="margin: 4px 0;"><strong>总体倾向：</strong>{preference}</p>
            </div>
            """
            
            folium.CircleMarker(
                location=[point["lat"], point["lng"]],
                radius=10,
                popup=folium.Popup(popup_html, max_width=300),
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.7,
                weight=2
            ).add_to(marker_cluster)
        
        output_path = self.output_dir / "sweet_salty_heatmap.html"
        m.save(str(output_path))
        
        print(f"Heatmap saved to {output_path}")
        return str(output_path)

    def create_heating_comparison_chart(self, heating_data: Dict[str, Any]) -> str:
        print("Creating heating comparison chart...")
        
        north_data = heating_data.get("regional_comparison", {}).get("north", {})
        south_data = heating_data.get("regional_comparison", {}).get("south", {})
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('南北方冬季取暖方式与能耗差异分析', fontsize=16, fontweight='bold')
        
        ax1 = axes[0, 0]
        categories = ['集中供暖', '壁挂炉', '电暖器', '空调制热']
        north_values = [0.85, 0.10, 0.05, 0.0]
        south_values = [0.0, 0.0, 0.35, 0.65]
        
        x = np.arange(len(categories))
        width = 0.35
        
        ax1.bar(x - width/2, north_values, width, label='北方', color=self.colors["north"], alpha=0.8)
        ax1.bar(x + width/2, south_values, width, label='南方', color=self.colors["south"], alpha=0.8)
        
        ax1.set_xlabel('取暖方式')
        ax1.set_ylabel('使用比例')
        ax1.set_title('取暖方式分布')
        ax1.set_xticks(x)
        ax1.set_xticklabels(categories, rotation=45)
        ax1.legend()
        ax1.set_ylim(0, 1)
        
        ax2 = axes[0, 1]
        cost_data = {
            '北方': north_data.get('avg_heating_cost_per_season', 2500),
            '南方': south_data.get('avg_heating_cost_per_season', 500)
        }
        
        colors = [self.colors["north"], self.colors["south"]]
        bars = ax2.bar(cost_data.keys(), cost_data.values(), color=colors, alpha=0.8)
        
        ax2.set_ylabel('取暖费用（元/季）')
        ax2.set_title('冬季取暖费用对比')
        
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.0f}',
                    ha='center', va='bottom')
        
        ax3 = axes[1, 0]
        days_data = {
            '北方': north_data.get('heating_days', 120),
            '南方': south_data.get('heating_days', 0)
        }
        
        bars = ax3.bar(days_data.keys(), days_data.values(), color=colors, alpha=0.8)
        
        ax3.set_ylabel('供暖天数')
        ax3.set_title('供暖时长对比')
        
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.0f}天',
                    ha='center', va='bottom')
        
        ax4 = axes[1, 1]
        temps = [-5, 10]
        regions = ['北方', '南方']
        
        bars = ax4.bar(regions, temps, color=colors, alpha=0.8)
        ax4.axhline(y=0, color='gray', linestyle='-', linewidth=0.5)
        
        ax4.set_ylabel('平均气温 (°C)')
        ax4.set_title('冬季平均气温对比')
        
        for bar in bars:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., 
                    height + (1 if height > 0 else -1.5),
                    f'{height:.1f}°C',
                    ha='center', va='bottom' if height > 0 else 'top')
        
        plt.tight_layout()
        
        output_path = self.output_dir / "heating_comparison.png"
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        
        print(f"Heating comparison chart saved to {output_path}")
        return str(output_path)

    def create_food_preference_radar(self, food_data: Dict[str, Any]) -> str:
        print("Creating food preference radar chart...")
        
        regional_summary = food_data.get("regional_summary", {})
        
        categories = ['甜食偏好', '咸食偏好', '辣食偏好', '清淡偏好', '夜宵需求', '下午茶需求']
        
        south_values = [
            regional_summary.get("south", {}).get("sweet_ratio_avg", 0.7) * 100,
            regional_summary.get("south", {}).get("salty_ratio_avg", 0.3) * 100,
            55,
            75,
            70,
            65
        ]
        
        north_values = [
            regional_summary.get("north", {}).get("sweet_ratio_avg", 0.45) * 100,
            regional_summary.get("north", {}).get("salty_ratio_avg", 0.55) * 100,
            35,
            40,
            45,
            30
        ]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=south_values,
            theta=categories,
            fill='toself',
            name='南方',
            line=dict(color=self.colors["south"]),
            fillcolor=f'rgba(242, 142, 44, 0.3)'
        ))
        
        fig.add_trace(go.Scatterpolar(
            r=north_values,
            theta=categories,
            fill='toself',
            name='北方',
            line=dict(color=self.colors["north"]),
            fillcolor=f'rgba(78, 121, 167, 0.3)'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    tickfont=dict(size=10)
                ),
                angularaxis=dict(
                    tickfont=dict(size=12)
                )
            ),
            showlegend=True,
            legend=dict(
                x=0.8,
                y=1.1,
                font=dict(size=12)
            ),
            title=dict(
                text='南北方饮食偏好雷达图',
                x=0.5,
                font=dict(size=16)
            ),
            width=800,
            height=600
        )
        
        output_path = self.output_dir / "food_preference_radar.html"
        plot(fig, filename=str(output_path), auto_open=False)
        
        print(f"Food preference radar saved to {output_path}")
        return str(output_path)

    def create_consumption_bar_chart(self, ecommerce_data: List[Dict]) -> str:
        print("Creating consumption bar chart...")
        
        south_data = next((d for d in ecommerce_data if d["region"] == "south"), None)
        north_data = next((d for d in ecommerce_data if d["region"] == "north"), None)
        
        if not south_data or not north_data:
            return ""
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        fig.suptitle('南北方电商消费习惯对比', fontsize=16, fontweight='bold')
        
        ax1 = axes[0]
        categories = ['甜食', '咸食', '辣食', '清淡']
        
        south_prefs = south_data.get("product_preferences", {}).get("food", {})
        north_prefs = north_data.get("product_preferences", {}).get("food", {})
        
        south_values = [
            south_prefs.get("sweet_ratio", 0.6) * 100,
            south_prefs.get("salty_ratio", 0.3) * 100,
            south_prefs.get("spicy_ratio", 0.55) * 100,
            south_prefs.get("light_ratio", 0.7) * 100
        ]
        
        north_values = [
            north_prefs.get("sweet_ratio", 0.45) * 100,
            north_prefs.get("salty_ratio", 0.55) * 100,
            north_prefs.get("spicy_ratio", 0.35) * 100,
            north_prefs.get("light_ratio", 0.35) * 100
        ]
        
        x = np.arange(len(categories))
        width = 0.35
        
        bars_north = ax1.bar(x - width/2, north_values, width, label='北方', 
                             color=self.colors["north"], alpha=0.8)
        bars_south = ax1.bar(x + width/2, south_values, width, label='南方', 
                             color=self.colors["south"], alpha=0.8)
        
        ax1.set_xlabel('食品类型')
        ax1.set_ylabel('购买比例 (%)')
        ax1.set_title('食品购买偏好对比')
        ax1.set_xticks(x)
        ax1.set_xticklabels(categories)
        ax1.legend()
        ax1.set_ylim(0, 100)
        
        ax2 = axes[1]
        clothing_categories = ['夏装', '冬装', '轻薄外套', '羽绒服']
        
        south_clothing = south_data.get("product_preferences", {}).get("clothing", {})
        north_clothing = north_data.get("product_preferences", {}).get("clothing", {})
        
        south_cloth_values = [
            south_clothing.get("summer_clothing_ratio", 0.6) * 100,
            south_clothing.get("winter_clothing_ratio", 0.4) * 100,
            south_clothing.get("light_jacket_usage", 0.85) * 100,
            south_clothing.get("down_jacket_usage", 0.5) * 100
        ]
        
        north_cloth_values = [
            north_clothing.get("summer_clothing_ratio", 0.45) * 100,
            north_clothing.get("winter_clothing_ratio", 0.55) * 100,
            north_clothing.get("light_jacket_usage", 0.6) * 100,
            north_clothing.get("down_jacket_usage", 0.9) * 100
        ]
        
        x2 = np.arange(len(clothing_categories))
        
        bars_north2 = ax2.bar(x2 - width/2, north_cloth_values, width, label='北方',
                              color=self.colors["north"], alpha=0.8)
        bars_south2 = ax2.bar(x2 + width/2, south_cloth_values, width, label='南方',
                              color=self.colors["south"], alpha=0.8)
        
        ax2.set_xlabel('服装类型')
        ax2.set_ylabel('购买/使用比例 (%)')
        ax2.set_title('服装消费偏好对比')
        ax2.set_xticks(x2)
        ax2.set_xticklabels(clothing_categories, rotation=45)
        ax2.legend()
        ax2.set_ylim(0, 100)
        
        plt.tight_layout()
        
        output_path = self.output_dir / "consumption_comparison.png"
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        
        print(f"Consumption bar chart saved to {output_path}")
        return str(output_path)

    def create_energy_consumption_chart(self, energy_data: Dict[str, Any]) -> str:
        print("Creating energy consumption chart...")
        
        annual_data = energy_data.get("annual_comparison", {})
        
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=('取暖能耗对比', '制冷能耗对比'),
            specs=[[{"type": "bar"}, {"type": "bar"}]]
        )
        
        north_heating = annual_data.get("north_total_heating_energy", 4000)
        south_heating = annual_data.get("south_total_heating_energy", 300)
        north_cooling = annual_data.get("north_total_cooling_energy", 900)
        south_cooling = annual_data.get("south_total_cooling_energy", 3600)
        
        fig.add_trace(
            go.Bar(
                x=['北方', '南方'],
                y=[north_heating, south_heating],
                marker_color=[self.colors["north"], self.colors["south"]],
                name='取暖能耗',
                text=[f'{north_heating} kWh', f'{south_heating} kWh'],
                textposition='auto'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=['北方', '南方'],
                y=[north_cooling, south_cooling],
                marker_color=[self.colors["north"], self.colors["south"]],
                name='制冷能耗',
                text=[f'{north_cooling} kWh', f'{south_cooling} kWh'],
                textposition='auto'
            ),
            row=1, col=2
        )
        
        fig.update_layout(
            title=dict(
                text='南北方年能耗对比分析 (kWh)',
                x=0.5,
                font=dict(size=16)
            ),
            showlegend=False,
            height=500,
            width=1000
        )
        
        fig.update_yaxes(title_text='能耗 (kWh)', row=1, col=1)
        fig.update_yaxes(title_text='能耗 (kWh)', row=1, col=2)
        
        output_path = self.output_dir / "energy_consumption.html"
        plot(fig, filename=str(output_path), auto_open=False)
        
        print(f"Energy consumption chart saved to {output_path}")
        return str(output_path)

    def create_festival_comparison_chart(self, festival_data: Dict[str, Any]) -> str:
        print("Creating festival comparison chart...")
        
        spring_festival = festival_data.get("spring_festival", {})
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        north_traditions = spring_festival.get("north", {}).get("key_traditions", [])
        south_traditions = spring_festival.get("south", {}).get("key_traditions", [])
        
        comparison_data = {
            '小年日期': {
                '北方': spring_festival.get("north", {}).get("xiaonian_date", "未知"),
                '南方': spring_festival.get("south", {}).get("xiaonian_date", "未知")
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
        
        ax.axis('off')
        
        table_data = [['对比项', '北方', '南方']]
        for key, value in comparison_data.items():
            table_data.append([key, value['北方'], value['南方']])
        
        colors = [['#f0f0f0', self.colors["north"], self.colors["south"]]]
        for _ in range(len(table_data) - 1):
            colors.append(['white', '#e8f4f8', '#fff5e6'])
        
        table = ax.table(
            cellText=table_data,
            cellColours=colors,
            cellLoc='center',
            loc='center',
            bbox=[0, 0.4, 1, 0.5]
        )
        
        table.auto_set_font_size(False)
        table.set_fontsize(12)
        table.scale(1, 2)
        
        ax.set_title('南北方春节习俗对比', fontsize=16, fontweight='bold', pad=20)
        
        ax.text(0.5, 0.25, '北方传统习俗：', fontsize=12, fontweight='bold', ha='center', transform=ax.transAxes)
        ax.text(0.5, 0.18, '、'.join(north_traditions), fontsize=10, ha='center', transform=ax.transAxes, wrap=True)
        
        ax.text(0.5, 0.08, '南方传统习俗：', fontsize=12, fontweight='bold', ha='center', transform=ax.transAxes)
        ax.text(0.5, 0.01, '、'.join(south_traditions), fontsize=10, ha='center', transform=ax.transAxes, wrap=True)
        
        output_path = self.output_dir / "festival_comparison.png"
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        
        print(f"Festival comparison chart saved to {output_path}")
        return str(output_path)

    def create_dialect_diversity_chart(self, dialect_data: Dict[str, Any]) -> str:
        print("Creating dialect diversity chart...")
        
        diversity = dialect_data.get("dialect_diversity_index", {})
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        fig.suptitle('南北方方言多样性对比', fontsize=16, fontweight='bold')
        
        ax1 = axes[0]
        regions = ['北方', '南方']
        diversity_scores = [diversity.get("north", 0.3), diversity.get("south", 0.8)]
        colors = [self.colors["north"], self.colors["south"]]
        
        bars = ax1.bar(regions, diversity_scores, color=colors, alpha=0.8)
        ax1.set_ylabel('方言多样性指数')
        ax1.set_title('方言多样性指数对比')
        ax1.set_ylim(0, 1)
        
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.2f}',
                    ha='center', va='bottom')
        
        ax2 = axes[1]
        
        north_dialects = dialect_data.get("regional_dialect_types", {}).get("north", {}).get("major_dialects", [])
        south_dialects = dialect_data.get("regional_dialect_types", {}).get("south", {}).get("major_dialects", [])
        
        ax2.text(0.1, 0.8, '北方主要方言：', fontsize=12, fontweight='bold')
        for i, dialect in enumerate(north_dialects):
            ax2.text(0.15, 0.7 - i * 0.08, f'• {dialect}', fontsize=10)
        
        ax2.text(0.55, 0.8, '南方主要方言：', fontsize=12, fontweight='bold')
        for i, dialect in enumerate(south_dialects):
            ax2.text(0.6, 0.7 - i * 0.08, f'• {dialect}', fontsize=10)
        
        ax2.axis('off')
        ax2.set_title('主要方言种类')
        
        explanation = dialect_data.get("dialect_diversity_index", {}).get("explanation", "")
        fig.text(0.5, 0.02, explanation, ha='center', fontsize=10, style='italic')
        
        plt.tight_layout()
        
        output_path = self.output_dir / "dialect_diversity.png"
        plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight')
        plt.close()
        
        print(f"Dialect diversity chart saved to {output_path}")
        return str(output_path)

    def create_all_visualizations(self, analysis_results: Dict[str, Any], 
                                   ecommerce_data: List[Dict]) -> Dict[str, str]:
        print("Creating all visualizations...")
        
        visualization_paths = {}
        
        if "sweet_salty_preferences" in analysis_results.get("food", {}):
            heatmap_data = analysis_results["food"]["sweet_salty_preferences"].get("heatmap_ready_data", {})
            visualization_paths["sweet_salty_heatmap"] = self.create_sweet_salty_heatmap(heatmap_data)
        
        if "heating_methods" in analysis_results.get("climate", {}):
            visualization_paths["heating_comparison"] = self.create_heating_comparison_chart(
                analysis_results["climate"]["heating_methods"]
            )
        
        if "food" in analysis_results:
            visualization_paths["food_preference_radar"] = self.create_food_preference_radar(
                analysis_results["food"].get("sweet_salty_preferences", {})
            )
        
        visualization_paths["consumption_comparison"] = self.create_consumption_bar_chart(ecommerce_data)
        
        if "energy_consumption" in analysis_results.get("climate", {}):
            visualization_paths["energy_consumption"] = self.create_energy_consumption_chart(
                analysis_results["climate"]["energy_consumption"]
            )
        
        if "festival_traditions" in analysis_results.get("culture", {}):
            visualization_paths["festival_comparison"] = self.create_festival_comparison_chart(
                analysis_results["culture"]["festival_traditions"]
            )
        
        if "dialect_usage" in analysis_results.get("culture", {}):
            visualization_paths["dialect_diversity"] = self.create_dialect_diversity_chart(
                analysis_results["culture"]["dialect_usage"]
            )
        
        return visualization_paths
