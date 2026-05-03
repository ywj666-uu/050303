#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
南北差异可视化分析系统
========================
一个综合性的数据分析平台，用于量化和展示中国南方与北方之间在多个维度的差异。

功能模块：
- 数据爬取：模拟社交媒体、电商、生活服务等平台数据
- 数据分析：饮食口味、消费习惯、气候适应、语言文化
- 可视化：热力图、动态图表、Web界面
"""

import sys
from pathlib import Path
from typing import Dict, List, Any

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from crawlers.social_media import SocialMediaCrawler
from crawlers.ecommerce import EcommerceCrawler
from crawlers.life_service import LifeServiceCrawler

from analysis.food_analyzer import FoodAnalyzer
from analysis.climate_analyzer import ClimateAnalyzer
from analysis.culture_analyzer import CultureAnalyzer

from visualization.visualizer import Visualizer

from config.settings import DATA_DIR, RESULTS_DIR


class NorthSouthAnalyzer:
    def __init__(self):
        self.social_media_data = []
        self.ecommerce_data = []
        self.life_service_data = []
        self.analysis_results = {}
        self.visualization_paths = {}

    def fetch_all_data(self) -> Dict[str, List[Dict[str, Any]]]:
        print("=" * 60)
        print("开始数据爬取...")
        print("=" * 60)
        
        print("\n[1/3] 爬取社交媒体数据...")
        social_crawler = SocialMediaCrawler()
        self.social_media_data = social_crawler.fetch_data()
        social_crawler.save_data(self.social_media_data)
        print(f"    成功获取 {len(self.social_media_data)} 个城市的社交媒体数据")
        
        print("\n[2/3] 爬取电商数据...")
        ecommerce_crawler = EcommerceCrawler()
        self.ecommerce_data = ecommerce_crawler.fetch_data()
        ecommerce_crawler.save_data(self.ecommerce_data)
        print(f"    成功获取 {len(self.ecommerce_data)} 个区域的电商数据")
        
        print("\n[3/3] 爬取生活服务数据...")
        life_service_crawler = LifeServiceCrawler()
        self.life_service_data = life_service_crawler.fetch_data()
        life_service_crawler.save_data(self.life_service_data)
        print(f"    成功获取 {len(self.life_service_data)} 个城市的生活服务数据")
        
        print("\n" + "=" * 60)
        print("数据爬取完成！")
        print("=" * 60)
        
        return {
            "social_media": self.social_media_data,
            "ecommerce": self.ecommerce_data,
            "life_service": self.life_service_data
        }

    def run_all_analysis(self) -> Dict[str, Any]:
        print("\n" + "=" * 60)
        print("开始数据分析...")
        print("=" * 60)
        
        if not self.social_media_data:
            print("警告：社交媒体数据为空，请先运行 fetch_all_data()")
            return {}
        
        print("\n[1/4] 分析饮食文化...")
        food_analyzer = FoodAnalyzer(
            self.social_media_data,
            self.ecommerce_data,
            self.life_service_data
        )
        
        food_analyzer.analyze_sweet_salty_preferences()
        food_analyzer.analyze_food_delivery_patterns()
        food_analyzer.analyze_ecommerce_food_trends()
        food_analyzer.save_results()
        
        self.analysis_results["food"] = food_analyzer.get_all_results()
        print("    饮食文化分析完成")
        
        print("\n[2/4] 分析气候适应...")
        climate_analyzer = ClimateAnalyzer(
            self.social_media_data,
            self.ecommerce_data,
            self.life_service_data
        )
        
        climate_analyzer.analyze_heating_methods()
        climate_analyzer.analyze_cooling_patterns()
        climate_analyzer.analyze_clothing_consumption()
        climate_analyzer.analyze_energy_consumption()
        climate_analyzer.analyze_transportation_climate_impact()
        climate_analyzer.save_results()
        
        self.analysis_results["climate"] = climate_analyzer.get_all_results()
        print("    气候适应分析完成")
        
        print("\n[3/4] 分析语言文化...")
        culture_analyzer = CultureAnalyzer(
            self.social_media_data,
            self.life_service_data
        )
        
        culture_analyzer.analyze_festival_traditions()
        culture_analyzer.analyze_dialect_usage()
        culture_analyzer.analyze_daily_lifestyle()
        culture_analyzer.analyze_social_interaction()
        culture_analyzer.save_results()
        
        self.analysis_results["culture"] = culture_analyzer.get_all_results()
        print("    语言文化分析完成")
        
        print("\n" + "=" * 60)
        print("数据分析完成！")
        print("=" * 60)
        
        return self.analysis_results

    def create_all_visualizations(self) -> Dict[str, str]:
        print("\n" + "=" * 60)
        print("开始可视化生成...")
        print("=" * 60)
        
        if not self.analysis_results:
            print("警告：分析结果为空，请先运行 run_all_analysis()")
            return {}
        
        visualizer = Visualizer()
        
        self.visualization_paths = visualizer.create_all_visualizations(
            self.analysis_results,
            self.ecommerce_data
        )
        
        print("\n" + "=" * 60)
        print("可视化生成完成！")
        print("=" * 60)
        
        print("\n生成的可视化文件：")
        for name, path in self.visualization_paths.items():
            if path:
                print(f"  - {name}: {path}")
        
        return self.visualization_paths

    def run_full_pipeline(self) -> Dict[str, Any]:
        print("\n" + "#" * 60)
        print("#      南北差异可视化分析系统 - 完整分析流程")
        print("#" * 60)
        
        self.fetch_all_data()
        self.run_all_analysis()
        self.create_all_visualizations()
        
        print("\n" + "#" * 60)
        print("#      完整分析流程完成！")
        print("#" * 60)
        
        return {
            "data": {
                "social_media": len(self.social_media_data),
                "ecommerce": len(self.ecommerce_data),
                "life_service": len(self.life_service_data)
            },
            "analysis": list(self.analysis_results.keys()),
            "visualizations": list(self.visualization_paths.keys())
        }

    def start_web_server(self, host: str = "0.0.0.0", port: int = 5000, debug: bool = True):
        print("\n" + "=" * 60)
        print(f"启动Web服务器: http://{host}:{port}")
        print("=" * 60)
        
        from web.app import app
        app.run(debug=debug, host=host, port=port)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="南北差异可视化分析系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py --fetch          # 仅爬取数据
  python main.py --analyze        # 仅进行分析
  python main.py --visualize        # 仅生成可视化
  python main.py --full            # 运行完整流程
  python main.py --web           # 启动Web服务器
  python main.py --full --web    # 运行完整流程并启动服务器
        """
    )
    
    parser.add_argument("--fetch", action="store_true", help="爬取数据")
    parser.add_argument("--analyze", action="store_true", help="进行数据分析")
    parser.add_argument("--visualize", action="store_true", help="生成可视化图表")
    parser.add_argument("--full", action="store_true", help="运行完整流程（爬取+分析+可视化）")
    parser.add_argument("--web", action="store_true", help="启动Web服务器")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Web服务器主机地址 (默认: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=5000, help="Web服务器端口 (默认: 5000)")
    parser.add_argument("--debug", action="store_true", default=True, help="启用调试模式 (默认: True)")
    
    args = parser.parse_args()
    
    analyzer = NorthSouthAnalyzer()
    
    if args.full:
        result = analyzer.run_full_pipeline()
        print(f"\n分析完成: {result}")
        
        if args.web:
            analyzer.start_web_server(args.host, args.port, args.debug)
    
    else:
        if args.fetch:
            analyzer.fetch_all_data()
        
        if args.analyze:
            if not analyzer.social_media_data:
                print("加载现有数据...")
                import json
                
                social_path = DATA_DIR / "social_media_data.json"
                if social_path.exists():
                    with open(social_path, 'r', encoding='utf-8') as f:
                        analyzer.social_media_data = json.load(f)
                
                ecommerce_path = DATA_DIR / "ecommerce_data.json"
                if ecommerce_path.exists():
                    with open(ecommerce_path, 'r', encoding='utf-8') as f:
                        analyzer.ecommerce_data = json.load(f)
                
                life_path = DATA_DIR / "life_service_data.json"
                if life_path.exists():
                    with open(life_path, 'r', encoding='utf-8') as f:
                        analyzer.life_service_data = json.load(f)
            
            analyzer.run_all_analysis()
        
        if args.visualize:
            if not analyzer.analysis_results:
                import json
                
                food_path = RESULTS_DIR / "food_analysis_results.json"
                climate_path = RESULTS_DIR / "climate_analysis_results.json"
                culture_path = RESULTS_DIR / "culture_analysis_results.json"
                ecommerce_path = DATA_DIR / "ecommerce_data.json"
                
                if food_path.exists() and climate_path.exists() and culture_path.exists():
                    print("加载现有分析结果...")
                    
                    with open(food_path, 'r', encoding='utf-8') as f:
                        analyzer.analysis_results["food"] = json.load(f)
                    
                    with open(climate_path, 'r', encoding='utf-8') as f:
                        analyzer.analysis_results["climate"] = json.load(f)
                    
                    with open(culture_path, 'r', encoding='utf-8') as f:
                        analyzer.analysis_results["culture"] = json.load(f)
                    
                    if ecommerce_path.exists():
                        with open(ecommerce_path, 'r', encoding='utf-8') as f:
                            analyzer.ecommerce_data = json.load(f)
            
            analyzer.create_all_visualizations()
        
        if args.web:
            analyzer.start_web_server(args.host, args.port, args.debug)
        
        if not any([args.fetch, args.analyze, args.visualize, args.web]):
            parser.print_help()
            print("\n\n提示: 使用 --full 参数运行完整分析流程，或 --web 启动Web服务器查看结果")


if __name__ == "__main__":
    main()
