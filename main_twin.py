#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
南北文化沉浸式数字孪生系统 - 主程序入口
================================================================================

系统架构:
├── twin/
│   ├── __init__.py          # 模块导出
│   ├── geo_fence.py         # 地理围栏与位置感知引擎
│   ├── fusion_profile.py    # 融合度画像引擎
│   ├── life_simulator.py    # 虚拟生活模拟器
│   ├── webgis_dashboard.py  # WebGIS交互式仪表盘
│   ├── spatio_temporal.py   # 时空演变数据模型
│   └── ai_scenario.py       # 生成式AI场景生成器接口
│
├── web/
│   └── templates/twin/      # 网页模板（待创建）
│
├── requirements.txt         # 依赖包
└── main_twin.py             # 本文件（主入口）

使用方法:
    # 查看帮助
    python main_twin.py --help
    
    # 地理编码测试
    python main_twin.py --geocode "北京市"
    
    # 生成融合度画像
    python main_twin.py --profile --home "广州市" --current "北京市"
    
    # 虚拟生活模拟
    python main_twin.py --simulate --source "上海市" --target "沈阳市"
    
    # 时空演变分析
    python main_twin.py --spatio-temporal
    
    # 启动WebGIS仪表盘
    python main_twin.py --web --port 5001
    
    # 完整演示
    python main_twin.py --demo

作者: 南北差异可视化分析系统开发团队
版本: 2.0.0
"""

import argparse
import sys
from pathlib import Path
from pprint import pprint
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from twin import (
    GeoFenceEngine, RegionType,
    FusionProfileEngine, UserPreferences, FusionVisualizer,
    VirtualLifeSimulator,
    SpatioTemporalDataStore, SpatioTemporalVisualizer,
    AIScenarioEngine, ScenarioType,
    WebGisDashboard
)


def print_header(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_separator():
    print("-" * 60)


def demo_geocoding():
    print_header("地理围栏与位置感知演示")
    
    engine = GeoFenceEngine(use_geocoding=False)
    
    test_cities = [
        "北京市",
        "上海市",
        "广州市",
        "沈阳市",
        "成都市",
        "武汉市",
        "西安市",
        "厦门市"
    ]
    
    results = []
    for city in test_cities:
        location = engine.geocode(city)
        if location:
            results.append(location)
            print(f"\n📍 {city}:")
            print(f"   坐标: ({location.coordinate.lat:.4f}°N, {location.coordinate.lng:.4f}°E)")
            print(f"   区域: {location.region_type.value} ({'北方' if location.is_north else '南方'})")
            print(f"   气候带: {location.climate_zone.value}")
    
    print_separator()
    print("\n📊 边界信息:")
    boundary = engine.get_region_boundary_info()
    pprint(boundary, width=60)
    
    return results


def demo_fusion_profile():
    print_header("南北融合度画像演示")
    
    geo_engine = GeoFenceEngine(use_geocoding=False)
    fusion_engine = FusionProfileEngine(geo_engine)
    
    test_cases = [
        {
            "user_id": "user_001",
            "home_city": "广州市",
            "current_city": "北京市",
            "description": "典型南方人生活在北方"
        },
        {
            "user_id": "user_002",
            "home_city": "沈阳市",
            "current_city": "上海市",
            "description": "典型北方人生活在南方"
        },
        {
            "user_id": "user_003",
            "home_city": "武汉市",
            "current_city": "成都市",
            "description": "边界地区，南北文化融合"
        }
    ]
    
    for case in test_cases:
        print(f"\n👤 {case['description']}")
        print(f"   家乡: {case['home_city']}")
        print(f"   现居: {case['current_city']}")
        print_separator()
        
        profile = fusion_engine.generate_profile(
            user_id=case["user_id"],
            home_city=case["home_city"],
            current_city=case["current_city"]
        )
        
        print(f"\n📊 融合度画像:")
        print(f"   用户ID: {profile.user_id}")
        print(f"   融合分数: {profile.fusion_score:.2%}")
        print(f"   融合等级: {profile.fusion_level.value}")
        print(f"   融合百分比: {profile.fusion_percentage:.1f}%")
        
        print(f"\n📈 各维度分数:")
        for dim, score in profile.dimension_scores.items():
            bar = "█" * int(score * 20) + "░" * (20 - int(score * 20))
            print(f"   {dim:12s} [{bar}] {score:5.0%}")
        
        print(f"\n💡 推荐建议:")
        for rec in profile.recommendations[:3]:
            print(f"   • {rec}")
        
        gauge_data = FusionVisualizer.create_fusion_gauge_data(profile)
        print(f"\n🎨 仪表盘数据:")
        print(f"   显示值: {gauge_data['display_value']}")
        print(f"   颜色: {gauge_data['gauge_color']}")
        
        print_separator()
    
    print("\n🔄 对比两个用户的融合度:")
    profile1 = fusion_engine.get_profile("user_001")
    profile2 = fusion_engine.get_profile("user_002")
    
    if profile1 and profile2:
        comparison = fusion_engine.compare_profiles(profile1, profile2)
        pprint(comparison, width=60)
    
    return fusion_engine


def demo_life_simulator():
    print_header("虚拟生活模拟器演示")
    
    geo_engine = GeoFenceEngine(use_geocoding=False)
    fusion_engine = FusionProfileEngine(geo_engine)
    simulator = VirtualLifeSimulator(geo_engine, fusion_engine)
    
    test_scenarios = [
        {
            "source": "广州市",
            "target": "北京市",
            "description": "南方人 → 北方（广州 → 北京）"
        },
        {
            "source": "沈阳市",
            "target": "上海市",
            "description": "北方人 → 南方（沈阳 → 上海）"
        }
    ]
    
    for scenario in test_scenarios:
        print(f"\n🌍 {scenario['description']}")
        print_separator()
        
        result = simulator.simulate_transition(
            user_id=f"sim_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            source_city=scenario["source"],
            target_city=scenario["target"]
        )
        
        print(f"\n📋 场景信息:")
        print(f"   标题: {result.title}")
        print(f"   预计适应天数: {result.estimated_adaptation_days} 天")
        print(f"   难度等级: {result.difficulty_level}/5")
        
        energy = result.energy_impact
        if energy:
            comparison = energy.get("cost_comparison", {}).get("comparison", {})
            diff = comparison.get("annual_difference", 0)
            percent = comparison.get("percentage_change", 0)
            
            print(f"\n💰 能源变化:")
            if diff > 0:
                print(f"   ⬆️ 年度支出增加: ¥{diff:,.0f} ({percent:+.1f}%)")
            elif diff < 0:
                print(f"   ⬇️ 年度支出减少: ¥{abs(diff):,.0f} ({percent:+.1f}%)")
            else:
                print(f"   ➡️ 支出变化不大")
            
            if comparison.get("change_description"):
                print(f"   说明: {comparison['change_description']}")
        
        print(f"\n🍜 饮食推荐 ({len(result.food_recommendations)} 道):")
        for i, food in enumerate(result.food_recommendations[:5], 1):
            stars = "★" * food.difficulty_level + "☆" * (5 - food.difficulty_level)
            print(f"   {i}. {food.dish_name:10s} [{stars}] 适应度: {food.adaptability_score:.0%}")
            print(f"      原因: {food.reason}")
        
        if result.lifestyle_adaptations:
            print(f"\n🏠 生活方式适应建议:")
            for key, tips in result.lifestyle_adaptations.items():
                if tips:
                    print(f"   📌 {key.replace('_', ' ').title()}:")
                    for tip in tips[:2]:
                        print(f"      • {tip}")
        
        if result.cultural_tips:
            print(f"\n🌏 文化小贴士:")
            for tip in result.cultural_tips[:3]:
                print(f"   💡 {tip}")
        
        print_separator()
    
    return simulator


def demo_spatio_temporal():
    print_header("时空演变数据模型演示")
    
    store = SpatioTemporalDataStore()
    
    print("\n📚 可用数据集:")
    datasets = store.list_datasets()
    for i, ds in enumerate(datasets, 1):
        print(f"\n   {i}. {ds['metric_name']}")
        print(f"      ID: {ds['data_id']}")
        print(f"      时间范围: {ds['start_year']} - {ds['end_year']}")
        print(f"      北方趋势: {ds['north_trend']}")
        print(f"      南方趋势: {ds['south_trend']}")
        print(f"      当前差距: {ds['current_gap']:,.0f}")
    
    print_separator()
    print("\n🔍 融合度分析:")
    
    analysis_datasets = [
        "food_sweet_preference_2010_2025",
        "heating_cost_2020_2025",
        "winter_clothing_ratio_2015_2025"
    ]
    
    for data_id in analysis_datasets:
        print(f"\n   📊 {data_id}:")
        analysis = store.get_convergence_analysis(data_id)
        
        if "error" in analysis:
            print(f"      错误: {analysis['error']}")
            continue
        
        info = analysis["analysis"]
        print(f"      最早差距: {info['earliest_gap']:,.2f}")
        print(f"      最新差距: {info['latest_gap']:,.2f}")
        print(f"      差距变化: {info['gap_reduction']:+.2f}")
        print(f"      融合速率: {info['convergence_rate_percent']:+.2f}%")
        print(f"      年均融合: {info['annual_convergence_rate_percent']:+.2f}%")
        print(f"      趋势: {'融合中' if info['is_converging'] else '分化中'}")
        
        if "insights" in analysis and analysis["insights"]:
            print(f"\n      💡 洞察:")
            for insight in analysis["insights"][:2]:
                print(f"         • {insight}")
    
    print_separator()
    print("\n📈 Chart.js 数据格式示例:")
    
    sample_dataset = store.get_dataset("heating_cost_2020_2025")
    if sample_dataset:
        chart_data = SpatioTemporalVisualizer.prepare_chartjs_data(sample_dataset)
        print(f"\n   标签: {chart_data['labels']}")
        print(f"   北方数据: {chart_data['datasets'][0]['data']}")
        print(f"   南方数据: {chart_data['datasets'][1]['data']}")
        print(f"\n   元数据:")
        pprint(chart_data['metadata'], width=60)
    
    return store


def demo_ai_scenario():
    print_header("生成式AI场景生成器演示")
    
    ai_engine = AIScenarioEngine()
    
    test_contexts = [
        {
            "user_name": "小明",
            "source_city": "广州市",
            "target_city": "北京市",
            "scenario_type": "southerner_in_north",
            "temperature": -8
        },
        {
            "user_name": "小红",
            "source_city": "沈阳市",
            "target_city": "上海市",
            "scenario_type": "northerner_in_south",
            "temperature": 8
        }
    ]
    
    for context in test_contexts:
        print(f"\n🎭 场景: {context['user_name']} - {context['source_city']} → {context['target_city']}")
        print_separator()
        
        result = ai_engine.provider.generate_scenario(
            prompt=f"生成{context['scenario_type']}的生活剧本",
            scenario_type=context["scenario_type"],
            user_context=context
        )
        
        content = result["content"]
        print(f"\n📖 标题: {content['title']}")
        print(f"\n🏠 开场场景:")
        print(content["opening_scene"].strip())
        
        if content["cultural_shocks"]:
            print(f"\n😲 文化冲击时刻:")
            for i, shock in enumerate(content["cultural_shocks"], 1):
                print(f"   {i}. {shock}")
        
        if content["adaptation_journey"]:
            print(f"\n🚀 适应旅程:")
            for i, step in enumerate(content["adaptation_journey"], 1):
                print(f"   {i}. {step}")
        
        advice = ai_engine.provider.generate_advice(context)
        if advice:
            print(f"\n💡 实用建议:")
            for i, tip in enumerate(advice, 1):
                print(f"   {i}. {tip}")
        
        print_separator()
    
    return ai_engine


def run_web_dashboard(port: int = 5001):
    print_header(f"启动WebGIS仪表盘 (端口: {port})")
    
    print(f"""
╔════════════════════════════════════════════════════════════╗
║                    南北文化数字孪生系统                        ║
║              WebGIS Interactive Dashboard                      ║
╠════════════════════════════════════════════════════════════╣
║                                                                ║
║  可用接口:                                                    ║
║  ┌────────────────────────────────────────────────────────┐  ║
║  │ 首页 & 仪表盘                                            │  ║
║  │  GET  /                  → 系统首页                      │  ║
║  │  GET  /dashboard         → 仪表盘主页                    │  ║
║  │  GET  /simulator         → 生活模拟器页面                 │  ║
║  │  GET  /profile           → 融合度画像页面                 │  ║
║  └────────────────────────────────────────────────────────┘  ║
║                                                                ║
║  ┌────────────────────────────────────────────────────────┐  ║
║  │ 地理围栏 API                                              │  ║
║  │  GET  /api/geocode?query=北京                           │  ║
║  │  GET  /api/reverse-geocode?lat=39.9&lng=116.4         │  ║
║  │  GET  /api/boundary/info                                │  ║
║  │  GET  /api/nearby-cities?city=北京&radius=200          │  ║
║  └────────────────────────────────────────────────────────┘  ║
║                                                                ║
║  ┌────────────────────────────────────────────────────────┐  ║
║  │ 融合度画像 API                                            │  ║
║  │  POST /api/profile/generate                              │  ║
║  │  GET  /api/profile/<user_id>                             │  ║
║  │  POST /api/profile/compare                                │  ║
║  └────────────────────────────────────────────────────────┘  ║
║                                                                ║
║  ┌────────────────────────────────────────────────────────┐  ║
║  │ 生活模拟 API                                              │  ║
║  │  POST /api/simulate/transition                           │  ║
║  │  POST /api/calculate/energy                              │  ║
║  │  POST /api/recommend/food                                │  ║
║  └────────────────────────────────────────────────────────┘  ║
║                                                                ║
║  访问地址: http://localhost:{port:<4d}                        ║
║  按 Ctrl+C 停止服务器                                         ║
╚════════════════════════════════════════════════════════════╝
""")
    
    dashboard = WebGisDashboard()
    dashboard.run(host='0.0.0.0', port=port, debug=True)


def run_full_demo():
    print("""
╔════════════════════════════════════════════════════════════╗
║                                                                ║
║           南北文化沉浸式数字孪生系统 - 完整演示                ║
║           North-South Cultural Digital Twin System            ║
║                                                                ║
║           版本: 2.0.0                                          ║
║           日期: 2025                                            ║
║                                                                ║
╚════════════════════════════════════════════════════════════╝
""")
    
    demo_geocoding()
    demo_fusion_profile()
    demo_life_simulator()
    demo_spatio_temporal()
    demo_ai_scenario()
    
    print("""
╔════════════════════════════════════════════════════════════╗
║                                                                ║
║                    ✅ 演示完成！                               ║
║                                                                ║
║  下一步操作建议:                                               ║
║  1. 运行 python main_twin.py --web 启动Web仪表盘              ║
║  2. 查看各模块源码，了解实现细节                                ║
║  3. 根据实际需求扩展功能                                       ║
║                                                                ║
╚════════════════════════════════════════════════════════════╝
""")


def main():
    parser = argparse.ArgumentParser(
        description="南北文化沉浸式数字孪生系统 - 主程序",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main_twin.py --demo                          # 运行完整演示
  python main_twin.py --geocode "北京市"              # 地理编码测试
  python main_twin.py --profile --home "广州市"       # 生成融合度画像
  python main_twin.py --simulate --source "上海" --target "北京"  # 生活模拟
  python main_twin.py --spatio-temporal               # 时空演变分析
  python main_twin.py --ai-scenario                   # AI场景生成
  python main_twin.py --web --port 5001               # 启动Web仪表盘
        """
    )
    
    parser.add_argument("--demo", action="store_true",
                        help="运行完整演示流程")
    parser.add_argument("--version", action="version", version="2.0.0")
    
    geo_group = parser.add_argument_group("地理围栏选项")
    geo_group.add_argument("--geocode", type=str, metavar="CITY",
                           help="对指定城市进行地理编码")
    
    profile_group = parser.add_argument_group("融合度画像选项")
    profile_group.add_argument("--profile", action="store_true",
                               help="生成融合度画像")
    profile_group.add_argument("--home", type=str, metavar="CITY",
                               help="家乡城市")
    profile_group.add_argument("--current", type=str, metavar="CITY",
                               help="当前居住城市")
    profile_group.add_argument("--user-id", type=str, metavar="ID",
                               help="用户ID")
    
    sim_group = parser.add_argument_group("生活模拟选项")
    sim_group.add_argument("--simulate", action="store_true",
                           help="运行虚拟生活模拟")
    sim_group.add_argument("--source", type=str, metavar="CITY",
                           help="源城市")
    sim_group.add_argument("--target", type=str, metavar="CITY",
                           help="目标城市")
    
    spatio_group = parser.add_argument_group("时空分析选项")
    spatio_group.add_argument("--spatio-temporal", action="store_true",
                              help="运行时空演变分析")
    
    ai_group = parser.add_argument_group("AI场景选项")
    ai_group.add_argument("--ai-scenario", action="store_true",
                          help="运行AI场景生成演示")
    
    web_group = parser.add_argument_group("Web选项")
    web_group.add_argument("--web", action="store_true",
                           help="启动WebGIS仪表盘")
    web_group.add_argument("--port", type=int, default=5001,
                           help="Web服务器端口 (默认: 5001)")
    
    args = parser.parse_args()
    
    if len(sys.argv) == 1:
        parser.print_help()
        print("\n💡 提示: 使用 --demo 运行完整演示，或 --help 查看所有选项")
        return
    
    if args.demo:
        run_full_demo()
        return
    
    if args.geocode:
        print_header("地理编码测试")
        engine = GeoFenceEngine(use_geocoding=False)
        location = engine.geocode(args.geocode)
        if location:
            print(f"\n📍 {args.geocode}:")
            pprint(location.to_dict(), width=60)
        else:
            print(f"\n❌ 未找到城市: {args.geocode}")
    
    if args.profile:
        if not args.home and not args.current:
            print("⚠️ 请至少提供 --home 或 --current 参数")
        else:
            print_header("融合度画像生成")
            geo_engine = GeoFenceEngine(use_geocoding=False)
            fusion_engine = FusionProfileEngine(geo_engine)
            
            user_id = args.user_id or f"user_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            profile = fusion_engine.generate_profile(
                user_id=user_id,
                home_city=args.home,
                current_city=args.current
            )
            
            print(f"\n📊 画像数据:")
            pprint(profile.to_dict(), width=60)
            
            gauge_data = FusionVisualizer.create_fusion_gauge_data(profile)
            print(f"\n🎨 仪表盘数据:")
            pprint(gauge_data, width=60)
    
    if args.simulate:
        if not args.source or not args.target:
            print("⚠️ 请提供 --source 和 --target 参数")
        else:
            print_header("虚拟生活模拟")
            geo_engine = GeoFenceEngine(use_geocoding=False)
            fusion_engine = FusionProfileEngine(geo_engine)
            simulator = VirtualLifeSimulator(geo_engine, fusion_engine)
            
            result = simulator.simulate_transition(
                user_id=f"sim_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                source_city=args.source,
                target_city=args.target
            )
            
            print(f"\n🌍 场景: {args.source} → {args.target}")
            print(f"📋 标题: {result.title}")
            print(f"⏱️  预计适应天数: {result.estimated_adaptation_days} 天")
            print(f"⚡ 难度等级: {result.difficulty_level}/5")
            
            if result.energy_impact:
                comparison = result.energy_impact.get("cost_comparison", {}).get("comparison", {})
                diff = comparison.get("annual_difference", 0)
                print(f"\n💰 能源变化: {'增加' if diff > 0 else '减少'} ¥{abs(diff):,.0f}/年")
            
            print(f"\n🍜 推荐菜品 ({len(result.food_recommendations)} 道):")
            for food in result.food_recommendations[:5]:
                print(f"   - {food.dish_name} (适应度: {food.adaptability_score:.0%})")
    
    if args.spatio_temporal:
        demo_spatio_temporal()
    
    if args.ai_scenario:
        demo_ai_scenario()
    
    if args.web:
        run_web_dashboard(port=args.port)


if __name__ == "__main__":
    main()
