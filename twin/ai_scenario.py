from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union, Callable
from enum import Enum
from datetime import datetime
from abc import ABC, abstractmethod
import json
import logging
from pathlib import Path

from twin.geo_fence import RegionType, GeoLocation
from twin.fusion_profile import FusionProfile
from twin.life_simulator import VirtualLifeScenario

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScenarioType(Enum):
    SOUTHERNER_IN_NORTH = "southerner_in_north"
    NORTHERNER_IN_SOUTH = "northerner_in_south"
    CULTURAL_EXCHANGE = "cultural_exchange"
    SEASONAL_ADAPTATION = "seasonal_adaptation"
    FESTIVAL_EXPERIENCE = "festival_experience"
    DAILY_LIFE = "daily_life"


class AIScenarioProvider(ABC):
    @abstractmethod
    def generate_scenario(self, prompt: str, **kwargs) -> Dict[str, Any]:
        pass
    
    @abstractmethod
    def generate_dialogue(self, context: Dict, **kwargs) -> str:
        pass
    
    @abstractmethod
    def generate_advice(self, user_context: Dict, **kwargs) -> List[str]:
        pass


class MockAIScenarioProvider(AIScenarioProvider):
    SCENARIO_TEMPLATES = {
        "southerner_in_north": {
            "title_template": "从{source_city}到{target_city}：一个南方人的北方生活日记",
            "opening_scene": """
清晨六点半，{name}被窗外的寒风惊醒。这是{name}从{source_city}搬到{target_city}的第三天。
昨晚{name}第一次体验了北方的集中供暖——室内温暖如春，但窗外却是零下{temp}度的严寒。

{name}想起了{source_city}的冬天：虽然也冷，但绝不会如此干燥。那时{name}冬天也会用空调取暖，
但更多时候是抱着暖水袋，喝着妈妈煲的汤...

"得适应啊..." {name}喃喃自语，同时开始搜索"北方冬季护肤攻略"。
            """,
            "cultural_shocks": [
                "第一次在北方菜市场买菜：老板问'要多少斤？'，{name}说'半斤'，老板一脸困惑",
                "在餐厅点菜：{name}点了'微辣'，结果辣得直喝水",
                "早上七点出门：发现北方人早餐喜欢吃咸的豆腐脑",
                "冬至那天：同事们都在讨论吃什么馅的饺子，{name}却想念妈妈做的汤圆"
            ],
            "adaptation_journey": [
                "第一周：每天都在怀念{source_city}的美食和气候",
                "第一个月：开始尝试北方的面食，发现其实也挺好吃的",
                "第三个月：学会了自己煲汤，把南方的味道带到北方",
                "半年后：成为了'南北通吃'的文化融合者"
            ]
        },
        "northerner_in_south": {
            "title_template": "从{source_city}到{target_city}：一个北方人的南方生活体验",
            "opening_scene": """
早上七点，{name}被窗外的鸟鸣和蝉鸣吵醒。这是{name}从{source_city}搬到{target_city}的第一周。

{name}打开窗户，一股湿热的空气扑面而来。{source_city}的七月虽然也热，但绝没有如此潮湿。
{name}想起了昨晚的经历：开着空调睡觉，凌晨却被冻醒——南方的空调制冷效果似乎比北方更强。

"这天气..." {name}擦了擦额头的汗，同时开始搜索"南方梅雨季节防潮攻略"。
            """,
            "cultural_shocks": [
                "第一次在南方菜市场买菜：{name}说'来两斤白菜'，老板一脸惊讶",
                "在餐厅点菜：{name}点了'不辣'，结果还是有一丝甜味",
                "早上八点出门：发现早餐店居然卖甜的豆腐脑",
                "冬至那天：同事们都在讨论吃什么馅的汤圆，{name}却想念妈妈包的饺子"
            ],
            "adaptation_journey": [
                "第一周：每天都在怀念{source_city}的干爽和面食",
                "第一个月：开始尝试南方的早茶，发现虾饺真的很好吃",
                "第三个月：学会了自己做馒头和面条，把北方的味道带到南方",
                "半年后：成为了'南北通吃'的文化融合者"
            ]
        }
    }
    
    def generate_scenario(self, prompt: str, **kwargs) -> Dict[str, Any]:
        scenario_type = kwargs.get('scenario_type', 'general')
        user_context = kwargs.get('user_context', {})
        
        source_city = user_context.get('source_city', '南方城市')
        target_city = user_context.get('target_city', '北方城市')
        user_name = user_context.get('user_name', '小明')
        temp = user_context.get('temperature', 10)
        
        if "southerner" in scenario_type or (source_city and self._is_southern_city(source_city)):
            template = self.SCENARIO_TEMPLATES["southerner_in_north"]
        elif "northerner" in scenario_type or (source_city and self._is_northern_city(source_city)):
            template = self.SCENARIO_TEMPLATES["northerner_in_south"]
        else:
            template = self.SCENARIO_TEMPLATES["southerner_in_north"]
        
        formatted = {
            "title": template["title_template"].format(
                source_city=source_city,
                target_city=target_city
            ),
            "opening_scene": template["opening_scene"].format(
                name=user_name,
                source_city=source_city,
                target_city=target_city,
                temp=temp
            ),
            "cultural_shocks": [
                shock.format(name=user_name, source_city=source_city, target_city=target_city)
                for shock in template["cultural_shocks"]
            ],
            "adaptation_journey": [
                journey.format(source_city=source_city)
                for journey in template["adaptation_journey"]
            ]
        }
        
        return {
            "generated_at": datetime.now().isoformat(),
            "provider": "mock_ai",
            "scenario_type": scenario_type,
            "content": formatted,
            "user_context": user_context
        }
    
    def generate_dialogue(self, context: Dict, **kwargs) -> str:
        dialogues = [
            "同事A：'今天中午吃什么？'",
            f"{context.get('user_name', '你')}：'我想试试你们北方的面食'",
            "同事A：'那我推荐你去吃XX面馆，他们家的刀削面特别正宗！'",
            f"{context.get('user_name', '你')}：'好啊，不过我不太能吃辣...'",
            "同事A：'放心，北方的辣和南方不一样，你可以要微辣的'",
            f"{context.get('user_name', '你')}：'那就试试看！'"
        ]
        
        return "\n".join(dialogues)
    
    def generate_advice(self, user_context: Dict, **kwargs) -> List[str]:
        scenario_type = user_context.get('scenario_type', '')
        
        if "southerner" in scenario_type:
            return [
                "冬季护肤：北方干燥，建议使用保湿护肤品，室内可放加湿器",
                "饮食适应：北方菜偏咸偏油，可主动要求少放盐，多喝温水",
                "穿着准备：冬季需要羽绒服、保暖内衣、雪地靴等装备",
                "沟通方式：北方人性格直爽，说话直接，不必过于敏感",
                "节日习俗：小年是腊月二十三，冬至吃饺子，入乡随俗",
                "生活节奏：北方作息普遍较早，注意调整生物钟"
            ]
        elif "northerner" in scenario_type:
            return [
                "防暑防潮：南方夏季湿热，建议使用除湿机，常备祛湿汤水",
                "饮食适应：南方菜偏甜偏清淡，可主动要求加辣",
                "穿着准备：冬季不需要厚重羽绒服，但轻薄外套必备",
                "沟通方式：南方人说话较为委婉，注意理解言外之意",
                "节日习俗：小年是腊月二十四，冬至吃汤圆，尊重当地传统",
                "生活节奏：南方夜生活丰富，作息可能延后，逐步适应"
            ]
        else:
            return [
                "保持开放心态：文化差异是正常的，不必过于焦虑",
                "主动沟通：有疑问主动询问，大多数人都很乐意解释",
                "尝试新事物：美食、习俗、方言，都是了解新文化的方式",
                "保持联系：与家乡亲友保持联系，缓解思乡之情",
                "寻找同乡：通过社交平台寻找同乡，互相帮助适应",
                "耐心等待：文化适应需要时间，给自己几个月的过渡期"
            ]
    
    def _is_southern_city(self, city: str) -> bool:
        southern_cities = ["上海", "广州", "深圳", "杭州", "南京", "成都", "重庆", 
                          "武汉", "长沙", "昆明", "贵阳", "南宁", "福州", "厦门",
                          "海口", "三亚", "苏州", "宁波", "无锡", "东莞", "佛山"]
        return any(s in city for s in southern_cities)
    
    def _is_northern_city(self, city: str) -> bool:
        northern_cities = ["北京", "天津", "沈阳", "大连", "哈尔滨", "长春",
                          "石家庄", "太原", "呼和浩特", "济南", "青岛", "郑州",
                          "西安", "兰州", "西宁", "银川", "乌鲁木齐"]
        return any(n in city for n in northern_cities)


class AIScenarioEngine:
    def __init__(self, provider: Optional[AIScenarioProvider] = None):
        self.provider = provider or MockAIScenarioProvider()
        self._scenario_cache: Dict[str, Dict] = {}
    
    def generate_virtual_life_script(self,
                                       scenario: VirtualLifeScenario,
                                       user_name: str = "小明") -> Dict[str, Any]:
        user_context = {
            "user_name": user_name,
            "source_city": scenario.source_location.city if scenario.source_location else "未知",
            "target_city": scenario.target_location.city if scenario.target_location else "未知",
            "scenario_type": scenario.scenario_type,
            "temperature": self._estimate_temperature(scenario),
            "energy_impact": scenario.energy_impact,
            "difficulty_level": scenario.difficulty_level
        }
        
        cache_key = f"{scenario.scenario_id}_{user_name}"
        if cache_key in self._scenario_cache:
            return self._scenario_cache[cache_key]
        
        ai_response = self.provider.generate_scenario(
            prompt=f"生成一个{user_context['scenario_type']}的生活模拟剧本",
            scenario_type=scenario.scenario_type,
            user_context=user_context
        )
        
        dialogue = self.provider.generate_dialogue(user_context)
        advice = self.provider.generate_advice(user_context)
        
        result = {
            "scenario_id": scenario.scenario_id,
            "generated_at": datetime.now().isoformat(),
            "user_name": user_name,
            "source_city": user_context["source_city"],
            "target_city": user_context["target_city"],
            "scenario_type": scenario.scenario_type,
            "story": {
                "title": ai_response["content"]["title"],
                "opening": ai_response["content"]["opening_scene"],
                "cultural_shocks": ai_response["content"]["cultural_shocks"],
                "adaptation_journey": ai_response["content"]["adaptation_journey"],
                "sample_dialogue": dialogue
            },
            "practical_advice": {
                "daily_life": advice[:3],
                "cultural_tips": advice[3:]
            },
            "data_insights": {
                "estimated_adaptation_days": scenario.estimated_adaptation_days,
                "difficulty_level": scenario.difficulty_level,
                "energy_impact_summary": self._summarize_energy_impact(scenario.energy_impact)
            }
        }
        
        self._scenario_cache[cache_key] = result
        return result
    
    def generate_fusion_profile_story(self,
                                        profile: FusionProfile,
                                        user_name: str = "用户") -> Dict[str, Any]:
        fusion_percent = profile.fusion_percentage
        fusion_level = profile.fusion_level
        
        story_intro = self._generate_fusion_intro(user_name, fusion_percent, fusion_level)
        
        dimension_stories = self._generate_dimension_stories(profile)
        
        return {
            "generated_at": datetime.now().isoformat(),
            "user_name": user_name,
            "fusion_score": profile.fusion_score,
            "fusion_percentage": fusion_percent,
            "fusion_level": fusion_level.value,
            "fusion_description": self._get_fusion_description(fusion_level),
            "story": {
                "introduction": story_intro,
                "dimensions": dimension_stories
            },
            "recommendations": profile.recommendations
        }
    
    def _generate_fusion_intro(self, user_name: str, fusion_percent: float, fusion_level) -> str:
        if fusion_percent >= 85:
            return f"""{user_name}，你的文化融合度高达 {fusion_percent}%！

你是一个典型的"南北通吃"文化融合者。无论是南方的甜食还是北方的面食，
你都能欣赏其中的美味。无论是南方的湿热还是北方的干冷，
你都能找到适应的方式。

这种文化包容力是非常宝贵的财富——你能轻松理解不同地域人的思维方式，
成为南北文化交流的桥梁。
"""
        elif fusion_percent >= 65:
            return f"""{user_name}，你的文化融合度为 {fusion_percent}%，属于"平衡型"。

你既保留了自己家乡的文化特色，又能欣赏和接受对方地域的文化。
这种平衡状态非常健康——你不会完全迷失自己的文化根脉，
同时也不会固步自封。

继续保持这种开放的心态，你的文化视野会越来越宽广。
"""
        elif fusion_percent >= 35:
            return f"""{user_name}，你的文化融合度为 {fusion_percent}%，偏向某一方文化。

这很正常——大多数人都会更认同自己成长地的文化。
你的文化特征很鲜明，这是你的独特之处。

不过，如果你愿意尝试更多对方地域的文化，可能会发现新的惊喜。
毕竟，文化融合不是要"变成"另一种人，而是让自己的世界更丰富。
"""
        else:
            return f"""{user_name}，你的文化融合度为 {fusion_percent}%，文化特征非常鲜明。

你对自己家乡文化的认同感很强，这是一件值得骄傲的事。
文化没有高低之分，每种文化都有其独特的魅力。

如果你有机会接触对方地域的文化，不妨以观察者的心态去体验——
不需要强迫自己"适应"，但可以尝试理解和欣赏其中的美好。
"""
    
    def _generate_dimension_stories(self, profile: FusionProfile) -> Dict[str, str]:
        stories = {}
        
        food_score = profile.dimension_scores.get("food", 0.5) * 100
        if food_score >= 70:
            stories["food"] = f"""
【饮食文化】你的口味融合度高达 {food_score:.1f}%！

你既能欣赏南方甜食的细腻，也能品味北方咸食的豪爽。
无论是甜粽子还是咸粽子，你都能吃出其中的美味。
这种"通吃"的能力让你在任何饭局上都游刃有余。
"""
        elif food_score >= 50:
            stories["food"] = f"""
【饮食文化】你的口味融合度为 {food_score:.1f}%，比较平衡。

你有自己偏好的口味，但也不排斥其他口味。
这是一种很健康的饮食态度——既享受家乡的味道，
也愿意尝试新的美食。
"""
        else:
            stories["food"] = f"""
【饮食文化】你的口味融合度为 {food_score:.1f}%，有明显的偏好。

这很正常——口味是从小养成的习惯，很难轻易改变。
不必强迫自己去适应不喜欢的口味，
但可以偶尔尝试一下，或许会有新的发现。
"""
        
        climate_score = profile.dimension_scores.get("climate", 0.5) * 100
        if climate_score >= 70:
            stories["climate"] = f"""
【气候适应】你的气候适应度高达 {climate_score:.1f}%！

无论是南方的湿热还是北方的干冷，你都能适应。
这种适应能力在现代社会非常宝贵——出差、旅游、迁居，
你都能很快适应当地的气候。
"""
        else:
            stories["climate"] = f"""
【气候适应】你的气候适应度为 {climate_score:.1f}%。

气候适应是比较主观的感受，没有对错之分。
如果你需要经常去对方地域出差或居住，
可以提前准备一些适应措施，让自己更舒适一些。
"""
        
        return stories
    
    def _get_fusion_description(self, fusion_level) -> str:
        descriptions = {
            "pure_south": "典型南方文化特征",
            "south_leaning": "偏向南方文化",
            "balanced": "南北文化平衡融合",
            "north_leaning": "偏向北方文化",
            "pure_north": "典型北方文化特征"
        }
        return descriptions.get(fusion_level.value, "未知类型")
    
    def _summarize_energy_impact(self, energy_impact: Dict) -> str:
        comparison = energy_impact.get("cost_comparison", {}).get("comparison", {})
        diff = comparison.get("annual_difference", 0)
        
        if diff > 0:
            return f"预计每年能源支出增加约 ¥{diff:,.0f}"
        elif diff < 0:
            return f"预计每年能源支出减少约 ¥{abs(diff):,.0f}"
        else:
            return "预计能源支出变化不大"
    
    def _estimate_temperature(self, scenario: VirtualLifeScenario) -> int:
        if scenario.scenario_type == "southerner_in_north":
            return -5
        elif scenario.scenario_type == "northerner_in_south":
            return 10
        else:
            return 15


def create_ai_engine(provider_type: str = "mock") -> AIScenarioEngine:
    if provider_type == "mock":
        provider = MockAIScenarioProvider()
    else:
        provider = MockAIScenarioProvider()
    
    return AIScenarioEngine(provider)
