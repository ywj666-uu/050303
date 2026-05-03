#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
南北差异可视化分析系统 - 测试模块
用于验证系统各模块的功能是否正常工作
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))


def test_config_module():
    print("=" * 50)
    print("测试配置模块...")
    print("=" * 50)
    
    try:
        from config import (
            BASE_DIR, DATA_DIR, RESULTS_DIR,
            CITIES_SOUTH, CITIES_NORTH,
            FOOD_CATEGORIES, CLIMATE_DATA
        )
        
        print(f"  [OK] BASE_DIR: {BASE_DIR}")
        print(f"  [OK] 南方城市数量: {len(CITIES_SOUTH)}")
        print(f"  [OK] 北方城市数量: {len(CITIES_NORTH)}")
        print(f"  [OK] 食品分类数量: {len(FOOD_CATEGORIES)}")
        print(f"  [OK] 气候数据加载成功")
        
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        return False


def test_crawler_module():
    print("\n" + "=" * 50)
    print("测试爬虫模块...")
    print("=" * 50)
    
    try:
        from crawlers import SocialMediaCrawler, EcommerceCrawler, LifeServiceCrawler
        
        print("\n  测试社交媒体爬虫...")
        social_crawler = SocialMediaCrawler()
        social_data = social_crawler.fetch_data()
        print(f"    [OK] 获取 {len(social_data)} 个城市的数据")
        
        print("\n  测试电商爬虫...")
        ecommerce_crawler = EcommerceCrawler()
        ecommerce_data = ecommerce_crawler.fetch_data()
        print(f"    [OK] 获取 {len(ecommerce_data)} 个区域的数据")
        
        print("\n  测试生活服务爬虫...")
        life_crawler = LifeServiceCrawler()
        life_data = life_crawler.fetch_data()
        print(f"    [OK] 获取 {len(life_data)} 个城市的数据")
        
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False


def test_analysis_module():
    print("\n" + "=" * 50)
    print("测试分析模块...")
    print("=" * 50)
    
    try:
        from crawlers import SocialMediaCrawler, EcommerceCrawler, LifeServiceCrawler
        from analysis import FoodAnalyzer, ClimateAnalyzer, CultureAnalyzer
        
        social_crawler = SocialMediaCrawler()
        social_data = social_crawler.fetch_data()
        
        ecommerce_crawler = EcommerceCrawler()
        ecommerce_data = ecommerce_crawler.fetch_data()
        
        life_crawler = LifeServiceCrawler()
        life_data = life_crawler.fetch_data()
        
        print("\n  测试饮食分析器...")
        food_analyzer = FoodAnalyzer(social_data, ecommerce_data, life_data)
        food_result = food_analyzer.analyze_sweet_salty_preferences()
        print(f"    [OK] 分析完成，包含 {len(food_result.get('heatmap_ready_data', {}).get('points', []))} 个城市数据点")
        
        print("\n  测试气候分析器...")
        climate_analyzer = ClimateAnalyzer(social_data, ecommerce_data, life_data)
        climate_result = climate_analyzer.analyze_heating_methods()
        print(f"    [OK] 分析完成，包含南北区域对比数据")
        
        print("\n  测试文化分析器...")
        culture_analyzer = CultureAnalyzer(social_data, life_data)
        culture_result = culture_analyzer.analyze_dialect_usage()
        print(f"    [OK] 分析完成，方言多样性数据已生成")
        
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False


def test_visualization_module():
    print("\n" + "=" * 50)
    print("测试可视化模块...")
    print("=" * 50)
    
    try:
        from crawlers import SocialMediaCrawler, EcommerceCrawler, LifeServiceCrawler
        from analysis import FoodAnalyzer, ClimateAnalyzer, CultureAnalyzer
        from visualization import Visualizer
        
        social_crawler = SocialMediaCrawler()
        social_data = social_crawler.fetch_data()
        
        ecommerce_crawler = EcommerceCrawler()
        ecommerce_data = ecommerce_crawler.fetch_data()
        
        life_crawler = LifeServiceCrawler()
        life_data = life_crawler.fetch_data()
        
        analysis_results = {}
        
        food_analyzer = FoodAnalyzer(social_data, ecommerce_data, life_data)
        food_analyzer.analyze_sweet_salty_preferences()
        analysis_results["food"] = food_analyzer.get_all_results()
        
        climate_analyzer = ClimateAnalyzer(social_data, ecommerce_data, life_data)
        climate_analyzer.analyze_heating_methods()
        climate_analyzer.analyze_energy_consumption()
        analysis_results["climate"] = climate_analyzer.get_all_results()
        
        culture_analyzer = CultureAnalyzer(social_data, life_data)
        culture_analyzer.analyze_festival_traditions()
        culture_analyzer.analyze_dialect_usage()
        analysis_results["culture"] = culture_analyzer.get_all_results()
        
        print("\n  创建可视化图表...")
        visualizer = Visualizer()
        viz_paths = visualizer.create_all_visualizations(analysis_results, ecommerce_data)
        
        print("  生成的可视化文件:")
        for name, path in viz_paths.items():
            if path:
                print(f"    [OK] {name}: {path}")
        
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False


def test_main_pipeline():
    print("\n" + "=" * 50)
    print("测试主流程...")
    print("=" * 50)
    
    try:
        from main import NorthSouthAnalyzer
        
        analyzer = NorthSouthAnalyzer()
        
        print("\n  [1/4] 数据爬取...")
        data = analyzer.fetch_all_data()
        print(f"      社交媒体数据: {data['social_media'].__len__()} 条")
        print(f"      电商数据: {data['ecommerce'].__len__()} 条")
        print(f"      生活服务数据: {data['life_service'].__len__()} 条")
        
        print("\n  [2/4] 数据分析...")
        analysis = analyzer.run_all_analysis()
        print(f"      分析模块: {list(analysis.keys())}")
        
        print("\n  [3/4] 可视化生成...")
        viz = analyzer.create_all_visualizations()
        print(f"      可视化文件数: {len([p for p in viz.values() if p])}")
        
        print("\n  [4/4] 主流程测试完成!")
        
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    print("#" * 60)
    print("#      南北差异可视化分析系统 - 完整测试")
    print("#" * 60)
    
    results = {}
    
    results["config"] = test_config_module()
    results["crawler"] = test_crawler_module()
    results["analysis"] = test_analysis_module()
    results["visualization"] = test_visualization_module()
    results["pipeline"] = test_main_pipeline()
    
    print("\n" + "#" * 60)
    print("#      测试结果汇总")
    print("#" * 60)
    
    all_passed = True
    for module, passed in results.items():
        status = "通过" if passed else "失败"
        status_icon = "[OK]" if passed else "[FAIL]"
        print(f"  {status_icon} {module}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("所有测试通过！系统运行正常。")
        print("\n使用说明:")
        print("  python main.py --full    # 运行完整分析流程")
        print("  python main.py --web     # 启动Web服务器")
        print("  python main.py --help    # 查看更多选项")
    else:
        print("部分测试失败，请检查错误信息。")
    print("=" * 60)
    
    return all_passed


if __name__ == "__main__":
    run_all_tests()
