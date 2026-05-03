#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
南北文化沉浸式数字孪生系统 - 主程序入口 (v2.1.0)
================================================================================

系统架构 (动态环境响应模型):
├── twin/
│   ├── __init__.py              # 模块导出
│   ├── geo_fence.py             # 地理围栏与位置感知引擎
│   ├── fusion_profile.py        # 融合度画像引擎
│   ├── environment_model.py     # 气候环境数据模型 (新增)
│   │   ├── ClimateEnvironment   # 气候环境数据类
│   │   ├── ClimateEnvironmentFactory # 动态环境工厂
│   │   └── ComfortIndexEngine   # 舒适度指数引擎
│   ├── dynamic_energy.py        # 动态能耗计算引擎 (新增)
│   │   ├── DynamicEnergyModel   # 动态能耗模型
│   │   ├── DynamicEnergyProfileFactory # 能耗配置工厂
│   │   └── DynamicEnergyCalculator # 动态能耗计算器
│   ├── life_simulator.py        # 虚拟生活模拟器 (升级)
│   │   ├── ComfortCurveData     # 舒适度曲线数据
│   │   ├── TransitionPainIndex  # 迁移痛苦指数
│   │   ├── ComfortCurveAnalyzer # 舒适度曲线分析器
│   │   └── VirtualLifeSimulator # 主模拟器类
│   ├── webgis_dashboard.py      # WebGIS交互式仪表盘
│   ├── spatio_temporal.py       # 时空演变数据模型
│   └── ai_scenario.py           # 生成式AI场景生成器接口
│
├── config/settings.py           # 系统配置
├── requirements.txt             # 依赖包
└── main_twin.py                 # 本文件（主入口）

核心重构特性:
1. 动态环境响应模型: 基于纬度、季节动态计算温度、湿度、日照
2. 动态能耗计算: 基于气候环境动态计算取暖/制冷天数、功率、成本
3. 舒适度曲线算法: 温度、湿度、风力、日照等多维度加权评分
4. 痛苦指数量化: 基于环境梯度差自动计算适应难度
5. 向后兼容: 保留旧的 RegionalEnergyBaseline 作为 fallback

使用方法:
    # 查看帮助
    python main_twin.py --help
    
    # 动态环境模型演示
    python main_twin.py --env --city "广州市"
    python main_twin.py --env --city "北京市" --season winter
    
    # 动态能耗对比
    python main_twin.py --energy --source "广州" --target "北京"
    
    # 舒适度曲线分析
    python main_twin.py --comfort --city "哈尔滨市"
    python main_twin.py --comfort --city "海口市"
    
    # 迁移痛苦指数分析
    python main_twin.py --pain --source "广州" --target "沈阳"
    
    # 升级版生活模拟
    python main_twin.py --simulate --source "上海市" --target "沈阳市"
    
    # 完整演示 (包含动态模型)
    python main_twin.py --demo
    
    # 启动WebGIS仪表盘
    python main_twin.py --web --port 5001

作者: 南北差异可视化分析系统开发团队
版本: 2.1.0
"""

import argparse
import sys
from pathlib import Path
from pprint import pprint
from datetime import datetime, date

sys.path.insert(0, str(Path(__file__).parent))

from twin import (
    GeoFenceEngine, RegionType, GeoLocation,
    FusionProfileEngine, UserPreferences, FusionVisualizer,
    VirtualLifeSimulator,
    SpatioTemporalDataStore, SpatioTemporalVisualizer,
    AIScenarioEngine, ScenarioType,
    WebGisDashboard,
    ClimateEnvironment, ClimateEnvironmentFactory,
    ComfortIndexEngine, DiscomfortIndex, ComfortLevel,
    EnvSeason,
    DynamicEnergyProfileFactory, DynamicEnergyCalculator, DynamicEnergyModel,
    ComfortCurveData, TransitionPainIndex, ComfortCurveAnalyzer,
    EnergyUsageProfile, HeatingType, CoolingType
)


def print_header(title: str):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_separator():
    print("-" * 70)


def print_bar(value: float, max_value: float = 1.0, width: int = 30):
    filled = int(value / max_value * width)
    empty = width - filled
    return "█" * filled + "░" * empty


def demo_environment_model():
    print_header("动态气候环境模型演示")
    
    geo_engine = GeoFenceEngine(use_geocoding=False)
    
    test_cases = [
        {"city": "哈尔滨市", "season": EnvSeason.WINTER, "description": "北方冬季"},
        {"city": "北京市", "season": EnvSeason.WINTER, "description": "华北冬季"},
        {"city": "上海市", "season": EnvSeason.WINTER, "description": "华东冬季"},
        {"city": "广州市", "season": EnvSeason.WINTER, "description": "华南冬季"},
        {"city": "海口市", "season": EnvSeason.WINTER, "description": "海南冬季"},
        {"city": "哈尔滨市", "season": EnvSeason.SUMMER, "description": "北方夏季"},
        {"city": "北京市", "season": EnvSeason.SUMMER, "description": "华北夏季"},
        {"city": "上海市", "season": EnvSeason.SUMMER, "description": "华东夏季"},
        {"city": "广州市", "season": EnvSeason.SUMMER, "description": "华南夏季"},
        {"city": "海口市", "season": EnvSeason.SUMMER, "description": "海南夏季"},
    ]
    
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║  动态环境模型特性说明:                                                  ║
║                                                                         ║
║  1. 温度计算: 基于纬度 + 季节动态计算                                   ║
║     - 冬季纬度敏感度: 0.6℃/纬度 (北方更冷)                             ║
║     - 夏季纬度敏感度: 0.25℃/纬度 (全国普遍高温)                        ║
║                                                                         ║
║  2. 湿度计算: 基于区域 + 季节动态计算                                   ║
║     - 南方夏季湿度: 70-85% (梅雨季节)                                  ║
║     - 北方冬季湿度: 30-40% (干燥)                                      ║
║                                                                         ║
║  3. 取暖/制冷阈值:                                                      ║
║     - 取暖阈值: 16℃ 以下需要取暖                                        ║
║     - 制冷阈值: 26℃ 以上需要制冷                                        ║
╚══════════════════════════════════════════════════════════════════════╝
""")
    
    results = []
    for case in test_cases:
        location = geo_engine.geocode(case["city"])
        if not location:
            continue
        
        env = ClimateEnvironmentFactory.create_from_location(location, case["season"])
        
        discomfort = ComfortIndexEngine.calculate_discomfort_index(env)
        
        results.append({
            "city": case["city"],
            "season": case["season"],
            "description": case["description"],
            "env": env,
            "discomfort": discomfort,
            "lat": location.coordinate.lat
        })
        
        print(f"\n📍 {case['city']} ({case['season'].value}) - {case['description']}")
        print_separator()
        
        print(f"   纬度: {location.coordinate.lat:.4f}°N")
        print(f"   区域: {location.region_type.value}")
        print(f"   气候带: {location.climate_zone.value}")
        
        print(f"\n   🌡️  温度:")
        print(f"      平均温度: {env.avg_temp:.1f}℃")
        print(f"      最高温度: {env.max_temp:.1f}℃")
        print(f"      最低温度: {env.min_temp:.1f}℃")
        print(f"      昼夜温差: {env.temp_variation:.1f}℃")
        print(f"      体感温度: {env.apparent_temp:.1f}℃")
        
        print(f"\n   💧 湿度:")
        print(f"      相对湿度: {env.relative_humidity:.0f}%")
        print(f"      露点温度: {env.dew_point:.1f}℃")
        
        print(f"\n   ☀️ 日照与风力:")
        print(f"      日日照时长: {env.sunshine_hours_per_day:.1f} 小时")
        print(f"      云量覆盖: {env.cloud_cover:.0%}")
        print(f"      平均风速: {env.wind_speed:.1f} m/s")
        print(f"      风寒系数: {env.wind_chill_factor:.2f}x")
        
        print(f"\n   📊 舒适度指数:")
        print(f"      不适度分数: {discomfort.overall_score:.2f}")
        print(f"      舒适等级: {discomfort.comfort_level.value}")
        print(f"      主要不适源: {discomfort.primary_discomfort}")
        
        print(f"\n   📈 各维度惩罚值 (0.0=舒适, 1.0=极不适):")
        print(f"      温度惩罚:  {print_bar(discomfort.temperature_penalty)} {discomfort.temperature_penalty:.2f}")
        print(f"      湿度惩罚:  {print_bar(discomfort.humidity_penalty)} {discomfort.humidity_penalty:.2f}")
        print(f"      风力惩罚:  {print_bar(discomfort.wind_penalty)} {discomfort.wind_penalty:.2f}")
        print(f"      日照惩罚:  {print_bar(discomfort.sunshine_penalty)} {discomfort.sunshine_penalty:.2f}")
        print(f"      温差惩罚:  {print_bar(discomfort.temp_variation_penalty)} {discomfort.temp_variation_penalty:.2f}")
        
        if discomfort.adaptation_tips:
            print(f"\n   💡 适应建议:")
            for tip in discomfort.adaptation_tips[:3]:
                print(f"      • {tip}")
    
    print_separator()
    print("\n📊 不同城市舒适度对比 (冬季):")
    
    winter_cities = [r for r in results if r["season"] == EnvSeason.WINTER]
    winter_cities.sort(key=lambda x: x["discomfort"].overall_score)
    
    print(f"\n   {'城市':<10} {'纬度':<10} {'平均温度':<12} {'湿度':<8} {'不适度':<10} {'舒适等级'}")
    print("   " + "-" * 70)
    
    for r in winter_cities:
        print(f"   {r['city']:<10} {r['lat']:<8.2f}°N {r['env'].avg_temp:>6.1f}℃    {r['env'].relative_humidity:>5.0f}%    {r['discomfort'].overall_score:>6.2f}    {r['discomfort'].comfort_level.value}")
    
    return results


def demo_dynamic_energy():
    print_header("动态能耗计算引擎演示")
    
    geo_engine = GeoFenceEngine(use_geocoding=False)
    
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║  动态能耗模型特性说明:                                                  ║
║                                                                         ║
║  1. 取暖天数计算:                                                        ║
║     - 基于纬度: 纬度越高，取暖天数越多                                   ║
║     - 基于温度: 温度越低，取暖天数越多                                   ║
║     - 北方集中供暖区域: 自动选择集中供暖类型                            ║
║                                                                         ║
║  2. 制冷天数计算:                                                        ║
║     - 基于纬度: 纬度越低，制冷天数越多                                   ║
║     - 基于温度: 温度越高，制冷天数越多                                   ║
║     - 南方夏季漫长: 制冷天数可达150天以上                                ║
║                                                                         ║
║  3. 取暖/制冷功率动态调整:                                               ║
║     - 取暖功率: -20℃时3.5kW, 0℃时2.5kW, 16℃时0kW                     ║
║     - 制冷功率: 26℃时0kW, 30℃时1.5kW, 40℃时2.5kW                     ║
╚══════════════════════════════════════════════════════════════════════╝
""")
    
    test_cities = [
        "哈尔滨市", "沈阳市", "北京市", "上海市", "武汉市",
        "成都市", "广州市", "海口市"
    ]
    
    all_profiles = {}
    
    for season in [EnvSeason.WINTER, EnvSeason.SUMMER]:
        print(f"\n🌿 {season.value.upper()} 季节能耗分析:")
        print_separator()
        
        print(f"\n   {'城市':<10} {'温度':<10} {'取暖天数':<10} {'制冷天数':<10} {'取暖功率':<10} {'制冷功率':<10}")
        print("   " + "-" * 65)
        
        for city in test_cities:
            location = geo_engine.geocode(city)
            if not location:
                continue
            
            env = ClimateEnvironmentFactory.create_from_location(location, season)
            profile = DynamicEnergyProfileFactory.create_from_environment(env)
            
            all_profiles[(city, season)] = {
                "env": env,
                "profile": profile,
                "location": location
            }
            
            print(f"   {city:<10} {env.avg_temp:>6.1f}℃    {profile.heating_days_per_year:>6}天    {profile.cooling_days_per_year:>6}天    {profile.heating_power_kw:>5.1f}kW    {profile.cooling_power_kw:>5.1f}kW")
    
    print_separator()
    print("\n💰 年度能源成本对比 (集中供暖 vs 空调取暖):")
    print_separator()
    
    comparison_cases = [
        {"source": "广州市", "target": "北京市", "description": "广州 → 北京 (南方人去北方)"},
        {"source": "沈阳市", "target": "上海市", "description": "沈阳 → 上海 (北方人去南方)"},
        {"source": "哈尔滨市", "target": "海口市", "description": "哈尔滨 → 海口 (极端对比)"}
    ]
    
    for case in comparison_cases:
        print(f"\n🌍 {case['description']}")
        print_separator()
        
        source_loc = geo_engine.geocode(case["source"])
        target_loc = geo_engine.geocode(case["target"])
        
        if not source_loc or not target_loc:
            continue
        
        source_env = ClimateEnvironmentFactory.create_from_location(source_loc)
        target_env = ClimateEnvironmentFactory.create_from_location(target_loc)
        
        source_profile = DynamicEnergyProfileFactory.create_from_environment(source_env)
        target_profile = DynamicEnergyProfileFactory.create_from_environment(target_env)
        
        source_is_central = source_loc.region_type == RegionType.NORTH
        target_is_central = target_loc.region_type == RegionType.NORTH
        
        result = DynamicEnergyCalculator.compare_energy_costs(
            source_profile, target_profile,
            source_is_central, target_is_central
        )
        
        print(f"\n   📍 源城市: {case['source']} ({source_loc.region_type.value})")
        print(f"      平均温度: {source_env.avg_temp:.1f}℃")
        print(f"      湿度: {source_env.relative_humidity:.0f}%")
        print(f"      取暖方式: {'集中供暖' if source_is_central else '空调/电暖'}")
        print(f"      年度取暖费: ¥{result['source']['heating']['annual_cost']:,.0f}")
        print(f"      年度制冷费: ¥{result['source']['cooling']['annual_cost']:,.0f}")
        print(f"      年度总费用: ¥{result['source']['total_annual']:,.0f}")
        
        print(f"\n   📍 目标城市: {case['target']} ({target_loc.region_type.value})")
        print(f"      平均温度: {target_env.avg_temp:.1f}℃")
        print(f"      湿度: {target_env.relative_humidity:.0f}%")
        print(f"      取暖方式: {'集中供暖' if target_is_central else '空调/电暖'}")
        print(f"      年度取暖费: ¥{result['target']['heating']['annual_cost']:,.0f}")
        print(f"      年度制冷费: ¥{result['target']['cooling']['annual_cost']:,.0f}")
        print(f"      年度总费用: ¥{result['target']['total_annual']:,.0f}")
        
        comparison = result["comparison"]
        print(f"\n   📊 费用变化:")
        if comparison["is_increase"]:
            print(f"      ⬆️ 年度支出增加: ¥{comparison['annual_difference']:,.0f}")
        else:
            print(f"      ⬇️ 年度支出减少: ¥{abs(comparison['annual_difference']):,.0f}")
        print(f"      变化百分比: {comparison['percentage_change']:+.1f}%")
        print(f"      说明: {comparison['change_description']}")
        
        if result.get("insights"):
            print(f"\n   💡 洞察:")
            for insight in result["insights"][:3]:
                print(f"      [{insight['type'].upper()}] {insight['title']}: {insight['message']}")
    
    return all_profiles


def demo_comfort_curve():
    print_header("舒适度曲线与痛苦指数算法演示")
    
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║  舒适度曲线算法说明:                                                    ║
║                                                                         ║
║  1. 多维度加权评分:                                                      ║
║     - 温度权重: 35%                                                      ║
║     - 湿度权重: 25%                                                      ║
║     - 风力权重: 15%                                                      ║
║     - 日照权重: 15%                                                      ║
║     - 温差权重: 10%                                                      ║
║                                                                         ║
║  2. 舒适阈值:                                                            ║
║     - 理想温度: 18-26℃                                                  ║
║     - 理想湿度: 40-60%                                                  ║
║     - 理想风速: 1-5 m/s                                                 ║
║     - 理想日照: 4-10 小时/天                                            ║
║     - 理想温差: ≤15℃                                                    ║
║                                                                         ║
║  3. 舒适等级:                                                            ║
║     - 极度舒适: 不适度 ≤ 0.10                                           ║
║     - 舒适: 不适度 0.10-0.25                                            ║
║     - 轻微不适: 不适度 0.25-0.40                                        ║
║     - 不适: 不适度 0.40-0.55                                            ║
║     - 非常不适: 不适度 0.55-0.75                                        ║
║     - 极度不适: 不适度 > 0.75                                            ║
╚══════════════════════════════════════════════════════════════════════╝
""")
    
    geo_engine = GeoFenceEngine(use_geocoding=False)
    
    test_cities = [
        "哈尔滨市", "沈阳市", "北京市", "太原市",
        "西安市", "上海市", "武汉市", "成都市",
        "杭州市", "福州市", "广州市", "南宁市", "海口市"
    ]
    
    comfort_data = []
    
    for season in [EnvSeason.WINTER, EnvSeason.SUMMER]:
        print(f"\n🌿 {season.value.upper()} 舒适度分析:")
        print_separator()
        
        print(f"\n   {'城市':<10} {'温度':<10} {'湿度':<10} {'不适度':<12} {'舒适等级':<15} {'主要不适源'}")
        print("   " + "-" * 70)
        
        for city in test_cities:
            location = geo_engine.geocode(city)
            if not location:
                continue
            
            env = ClimateEnvironmentFactory.create_from_location(location, season)
            discomfort = ComfortIndexEngine.calculate_discomfort_index(env)
            
            comfort_data.append({
                "city": city,
                "season": season,
                "env": env,
                "discomfort": discomfort,
                "location": location
            })
            
            level_desc = {
                "extremely_comfortable": "极度舒适",
                "comfortable": "舒适",
                "mildly_uncomfortable": "轻微不适",
                "uncomfortable": "不适",
                "very_uncomfortable": "非常不适",
                "extremely_uncomfortable": "极度不适"
            }
            
            print(f"   {city:<10} {env.avg_temp:>6.1f}℃    {env.relative_humidity:>5.0f}%    {discomfort.overall_score:>8.2f}    {level_desc.get(discomfort.comfort_level.value, discomfort.comfort_level.value):<12}    {discomfort.primary_discomfort}")
    
    print_separator()
    print("\n📈 不同城市舒适度排名 (冬季):")
    
    winter_data = [d for d in comfort_data if d["season"] == EnvSeason.WINTER]
    winter_data.sort(key=lambda x: x["discomfort"].overall_score)
    
    print(f"\n   排名 {'城市':<10} {'不适度':<10} {'舒适等级':<15} {'温度':<10} {'湿度'}")
    print("   " + "-" * 65)
    
    for rank, data in enumerate(winter_data, 1):
        level_desc = {
            "extremely_comfortable": "极度舒适",
            "comfortable": "舒适",
            "mildly_uncomfortable": "轻微不适",
            "uncomfortable": "不适",
            "very_uncomfortable": "非常不适",
            "extremely_uncomfortable": "极度不适"
        }
        
        print(f"   {rank:>3d}  {data['city']:<10} {data['discomfort'].overall_score:>8.2f}    {level_desc.get(data['discomfort'].comfort_level.value, data['discomfort'].comfort_level.value):<12}    {data['env'].avg_temp:>6.1f}℃    {data['env'].relative_humidity:>4.0f}%")
    
    print_separator()
    print("\n📈 不同城市舒适度排名 (夏季):")
    
    summer_data = [d for d in comfort_data if d["season"] == EnvSeason.SUMMER]
    summer_data.sort(key=lambda x: x["discomfort"].overall_score)
    
    print(f"\n   排名 {'城市':<10} {'不适度':<10} {'舒适等级':<15} {'温度':<10} {'湿度'}")
    print("   " + "-" * 65)
    
    for rank, data in enumerate(summer_data, 1):
        level_desc = {
            "extremely_comfortable": "极度舒适",
            "comfortable": "舒适",
            "mildly_uncomfortable": "轻微不适",
            "uncomfortable": "不适",
            "very_uncomfortable": "非常不适",
            "extremely_uncomfortable": "极度不适"
        }
        
        print(f"   {rank:>3d}  {data['city']:<10} {data['discomfort'].overall_score:>8.2f}    {level_desc.get(data['discomfort'].comfort_level.value, data['discomfort'].comfort_level.value):<12}    {data['env'].avg_temp:>6.1f}℃    {data['env'].relative_humidity:>4.0f}%")
    
    return comfort_data


def demo_transition_pain():
    print_header("迁移痛苦指数分析演示")
    
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║  迁移痛苦指数算法说明:                                                  ║
║                                                                         ║
║  1. 痛苦指数计算 (多维度加权):                                          ║
║     - 温度变化痛苦: 35% (温差每20℃增加1.0)                            ║
║     - 湿度变化痛苦: 25% (湿度每40%增加1.0)                            ║
║     - 气候转移痛苦: 25% (南北转移0.5-0.6, 同区域0.1)                 ║
║     - 不适度增加痛苦: 15% (目标比源更不适时增加)                       ║
║                                                                         ║
║  2. 痛苦等级:                                                            ║
║     - 极低: 痛苦指数 ≤ 0.20  (预计适应: 7天)                          ║
║     - 低: 痛苦指数 0.20-0.40 (预计适应: 15天)                         ║
║     - 中等: 痛苦指数 0.40-0.60 (预计适应: 30天)                       ║
║     - 高: 痛苦指数 0.60-0.80 (预计适应: 45天)                         ║
║     - 极高: 痛苦指数 > 0.80 (预计适应: 60天)                           ║
╚══════════════════════════════════════════════════════════════════════╝
""")
    
    geo_engine = GeoFenceEngine(use_geocoding=False)
    
    test_transitions = [
        {"source": "广州市", "target": "北京市", "description": "广州 → 北京 (南→北)"},
        {"source": "北京市", "target": "广州市", "description": "北京 → 广州 (北→南)"},
        {"source": "哈尔滨市", "target": "海口市", "description": "哈尔滨 → 海口 (极端北→南)"},
        {"source": "海口市", "target": "哈尔滨市", "description": "海口 → 哈尔滨 (极端南→北)"},
        {"source": "上海市", "target": "杭州市", "description": "上海 → 杭州 (同区域)"},
        {"source": "成都市", "target": "重庆市", "description": "成都 → 重庆 (同区域)"},
    ]
    
    for transition in test_transitions:
        print(f"\n🌍 {transition['description']}")
        print_separator()
        
        source_loc = geo_engine.geocode(transition["source"])
        target_loc = geo_engine.geocode(transition["target"])
        
        if not source_loc or not target_loc:
            continue
        
        source_env = ClimateEnvironmentFactory.create_from_location(source_loc)
        target_env = ClimateEnvironmentFactory.create_from_location(target_loc)
        
        source_comfort = ComfortCurveAnalyzer.analyze_comfort_curve(source_env)
        target_comfort = ComfortCurveAnalyzer.analyze_comfort_curve(target_env)
        
        pain = ComfortCurveAnalyzer.calculate_transition_pain(
            source_env, target_env, source_comfort, target_comfort
        )
        
        print(f"\n   📍 源城市: {transition['source']}")
        print(f"      区域: {source_loc.region_type.value}")
        print(f"      温度: {source_env.avg_temp:.1f}℃")
        print(f"      湿度: {source_env.relative_humidity:.0f}%")
        print(f"      舒适指数: {source_comfort.comfort_index:.2f} (不适度: {source_comfort.discomfort_score:.2f})")
        print(f"      舒适等级: {source_comfort.comfort_level.value}")
        
        print(f"\n   📍 目标城市: {transition['target']}")
        print(f"      区域: {target_loc.region_type.value}")
        print(f"      温度: {target_env.avg_temp:.1f}℃")
        print(f"      湿度: {target_env.relative_humidity:.0f}%")
        print(f"      舒适指数: {target_comfort.comfort_index:.2f} (不适度: {target_comfort.discomfort_score:.2f})")
        print(f"      舒适等级: {target_comfort.comfort_level.value}")
        
        print(f"\n   📊 环境变化:")
        print(f"      温度变化: {target_env.avg_temp - source_env.avg_temp:+.1f}℃")
        print(f"      湿度变化: {target_env.relative_humidity - source_env.relative_humidity:+.0f}%")
        
        print(f"\n   📈 痛苦指数分析:")
        print(f"      总体痛苦指数: {print_bar(pain.overall_pain_score)} {pain.overall_pain_score:.2f}")
        print(f"      温度变化痛苦: {print_bar(pain.temp_change_pain)} {pain.temp_change_pain:.2f}")
        print(f"      湿度变化痛苦: {print_bar(pain.humidity_change_pain)} {pain.humidity_change_pain:.2f}")
        print(f"      气候转移痛苦: {print_bar(pain.climate_shift_pain)} {pain.climate_shift_pain:.2f}")
        
        print(f"\n   ⚡ 评估结果:")
        print(f"      痛苦等级: {pain.pain_level}")
        print(f"      预计适应天数: {pain.estimated_adaptation_days} 天")
        
        if pain.key_challenges:
            print(f"\n   🎯 主要挑战:")
            for challenge in pain.key_challenges:
                print(f"      • {challenge}")
        
        if pain.adaptation_strategies:
            print(f"\n   💡 适应策略:")
            for strategy in pain.adaptation_strategies:
                print(f"      • {strategy}")
    
    return test_transitions


def demo_geocoding():
    print_header("地理围栏与位置感知演示")
    
    engine = GeoFenceEngine(use_geocoding=False)
    
    test_cities = [
        "北京市", "上海市", "广州市", "沈阳市",
        "成都市", "武汉市", "西安市", "厦门市"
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
        
        print_separator()
    
    return fusion_engine


def demo_life_simulator():
    print_header("升级版虚拟生活模拟器演示")
    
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
        
        print(f"\n🌡️  气候环境对比:")
        print(f"   源城市 {scenario['source']}:")
        print(f"      平均温度: {result.source_environment.avg_temp:.1f}℃")
        print(f"      相对湿度: {result.source_environment.relative_humidity:.0f}%")
        print(f"      舒适指数: {result.source_comfort.comfort_index:.2f}")
        print(f"      舒适等级: {result.source_comfort.comfort_level.value}")
        
        print(f"\n   目标城市 {scenario['target']}:")
        print(f"      平均温度: {result.target_environment.avg_temp:.1f}℃")
        print(f"      相对湿度: {result.target_environment.relative_humidity:.0f}%")
        print(f"      舒适指数: {result.target_comfort.comfort_index:.2f}")
        print(f"      舒适等级: {result.target_comfort.comfort_level.value}")
        
        print(f"\n📊 迁移痛苦指数:")
        print(f"   总体痛苦指数: {print_bar(result.transition_pain.overall_pain_score)} {result.transition_pain.overall_pain_score:.2f}")
        print(f"   痛苦等级: {result.transition_pain.pain_level}")
        
        energy = result.energy_impact
        if energy:
            comparison = energy.get("cost_comparison", {}).get("comparison", {})
            diff = comparison.get("annual_difference", 0)
            
            print(f"\n💰 能源变化:")
            if diff > 0:
                print(f"   ⬆️ 年度支出增加: ¥{diff:,.0f}")
            elif diff < 0:
                print(f"   ⬇️ 年度支出减少: ¥{abs(diff):,.0f}")
            else:
                print(f"   ➡️ 支出变化不大")
        
        print(f"\n🍜 饮食推荐 ({len(result.food_recommendations)} 道):")
        for i, food in enumerate(result.food_recommendations[:5], 1):
            stars = "★" * food.difficulty_level + "☆" * (5 - food.difficulty_level)
            print(f"   {i}. {food.dish_name:10s} [{stars}] 适应度: {food.adaptability_score:.0%}")
        
        if result.transition_pain.key_challenges:
            print(f"\n🎯 主要挑战:")
            for challenge in result.transition_pain.key_challenges:
                print(f"   • {challenge}")
        
        if result.transition_pain.adaptation_strategies:
            print(f"\n💡 适应策略:")
            for strategy in result.transition_pain.adaptation_strategies[:5]:
                print(f"   • {strategy}")
        
        print_separator()
    
    return simulator


def run_web_dashboard(port: int = 5001):
    print_header(f"启动WebGIS仪表盘 (端口: {port})")
    
    print(f"""
╔══════════════════════════════════════════════════════════════════════╗
║                    南北文化数字孪生系统 v2.1.0                           ║
║              WebGIS Interactive Dashboard (动态环境响应模型)             ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                         ║
║  新增特性:                                                              ║
║  ┌──────────────────────────────────────────────────────────────────┐ ║
║  │ 1. 动态气候环境模型:                                               │ ║
║  │    - 基于纬度 + 季节动态计算温度、湿度、日照                       │ ║
║  │    - 支持体感温度、风寒系数计算                                    │ ║
║  │                                                                     │ ║
║  │ 2. 动态能耗计算引擎:                                               │ ║
║  │    - 基于气候环境动态计算取暖/制冷天数、功率                       │ ║
║  │    - 集中供暖/空调取暖自动切换                                     │ ║
║  │                                                                     │ ║
║  │ 3. 舒适度曲线算法:                                                 │ ║
│  │    - 温度、湿度、风力、日照、温差五维度加权评分                    │ ║
│  │    - 六等级舒适程度判定                                            │ ║
│  │                                                                     │ ║
│  │ 4. 迁移痛苦指数:                                                   │ ║
│  │    - 基于环境梯度差自动计算适应难度                                │ ║
│  │    - 个性化适应策略推荐                                            │ ║
│  └──────────────────────────────────────────────────────────────────┘ ║
║                                                                         ║
║  访问地址: http://localhost:{port:<4d}                                  ║
║  按 Ctrl+C 停止服务器                                                   ║
╚══════════════════════════════════════════════════════════════════════╝
""")
    
    dashboard = WebGisDashboard()
    dashboard.run(host='0.0.0.0', port=port, debug=True)


def run_full_demo():
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                         ║
║      南北文化沉浸式数字孪生系统 - 完整演示 (v2.1.0)                     ║
║      North-South Cultural Digital Twin System                           ║
║                                                                         ║
║      版本: 2.1.0 (动态环境响应模型)                                     ║
║      日期: 2025-05-03                                                  ║
║                                                                         ║
╚══════════════════════════════════════════════════════════════════════╝

新增特性演示:
  ✓ 动态气候环境模型 (基于纬度+季节)
  ✓ 动态能耗计算引擎
  ✓ 舒适度曲线算法 (五维度加权)
  ✓ 迁移痛苦指数分析
  ✓ 向后兼容旧版 API
""")
    
    demo_environment_model()
    demo_dynamic_energy()
    demo_comfort_curve()
    demo_transition_pain()
    demo_geocoding()
    demo_fusion_profile()
    demo_life_simulator()
    
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                         ║
║                    ✅ 演示完成！ (v2.1.0)                              ║
║                                                                         ║
║  核心改进:                                                              ║
║  ┌──────────────────────────────────────────────────────────────────┐ ║
│  │ 1. 静态常量 → 动态模型                                            │ ║
│  │    - NORTH_BASELINE 硬编码 → 基于纬度+季节动态计算                │ ║
│  │    - 能耗模型随环境变量实时波动                                    │ ║
│  │                                                                     │ ║
│  │ 2. 规则堆砌 → 算法挖掘                                            │ ║
│  │    - 五维度加权舒适度曲线算法                                      │ ║
│  │    - 基于温湿度梯度差的痛苦指数量化                                │ ║
│  │                                                                     │ ║
│  │ 3. 展示数据 → 模拟生活                                            │ ║
│  │    - 动态环境响应                                                  │ ║
│  │    - 个性化适应策略                                                │ ║
│  └──────────────────────────────────────────────────────────────────┘ ║
║                                                                         ║
║  下一步操作建议:                                                        ║
║  1. 运行 python main_twin.py --env --city "北京市" 查看动态环境       ║
║  2. 运行 python main_twin.py --pain --source "广州" --target "沈阳"   ║
║  3. 运行 python main_twin.py --web 启动Web仪表盘                      ║
║                                                                         ║
╚══════════════════════════════════════════════════════════════════════╝
""")


def main():
    parser = argparse.ArgumentParser(
        description="南北文化沉浸式数字孪生系统 v2.1.0 - 主程序",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
新增命令 (v2.1.0 动态环境响应模型):
  python main_twin.py --env --city "北京市"
  python main_twin.py --env --city "广州市" --season winter
  python main_twin.py --energy --source "广州" --target "北京"
  python main_twin.py --comfort --city "哈尔滨市"
  python main_twin.py --pain --source "广州" --target "沈阳"

原有命令:
  python main_twin.py --demo                          # 运行完整演示
  python main_twin.py --geocode "北京市"              # 地理编码测试
  python main_twin.py --profile --home "广州市"       # 生成融合度画像
  python main_twin.py --simulate --source "上海" --target "北京"  # 生活模拟
  python main_twin.py --web --port 5001               # 启动Web仪表盘
        """
    )
    
    parser.add_argument("--demo", action="store_true",
                        help="运行完整演示流程 (包含动态模型)")
    parser.add_argument("--version", action="version", version="2.1.0")
    
    env_group = parser.add_argument_group("动态环境模型选项")
    env_group.add_argument("--env", action="store_true",
                           help="运行动态气候环境模型演示")
    env_group.add_argument("--city", type=str, metavar="CITY",
                           help="指定城市名称 (用于 --env 或 --comfort)")
    env_group.add_argument("--season", type=str, choices=["spring", "summer", "autumn", "winter"],
                           help="指定季节 (默认根据当前时间自动判断)")
    
    energy_group = parser.add_argument_group("动态能耗计算选项")
    energy_group.add_argument("--energy", action="store_true",
                              help="运行动态能耗计算演示")
    
    comfort_group = parser.add_argument_group("舒适度曲线选项")
    comfort_group.add_argument("--comfort", action="store_true",
                                help="运行舒适度曲线分析演示")
    
    pain_group = parser.add_argument_group("迁移痛苦指数选项")
    pain_group.add_argument("--pain", action="store_true",
                            help="运行迁移痛苦指数分析演示")
    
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
    
    web_group = parser.add_argument_group("Web选项")
    web_group.add_argument("--web", action="store_true",
                           help="启动WebGIS仪表盘")
    web_group.add_argument("--port", type=int, default=5001,
                           help="Web服务器端口 (默认: 5001)")
    
    args = parser.parse_args()
    
    if len(sys.argv) == 1:
        parser.print_help()
        print("\n💡 提示: 使用 --demo 运行完整演示，或 --help 查看所有选项")
        print("💡 新功能: 使用 --env, --energy, --comfort, --pain 体验动态环境响应模型")
        return
    
    season_map = {
        "spring": EnvSeason.SPRING,
        "summer": EnvSeason.SUMMER,
        "autumn": EnvSeason.AUTUMN,
        "winter": EnvSeason.WINTER
    }
    
    if args.demo:
        run_full_demo()
        return
    
    if args.env:
        demo_environment_model()
    
    if args.energy:
        demo_dynamic_energy()
    
    if args.comfort:
        demo_comfort_curve()
    
    if args.pain:
        demo_transition_pain()
    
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
            demo_life_simulator()
    
    if args.web:
        run_web_dashboard(port=args.port)


if __name__ == "__main__":
    main()
