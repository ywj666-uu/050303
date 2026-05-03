from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union, Callable
from enum import Enum
import logging
from pathlib import Path
import json
from datetime import datetime, date
from abc import ABC, abstractmethod

from flask import Flask, render_template, jsonify, request, Blueprint

from twin.geo_fence import GeoFenceEngine, GeoLocation, RegionType
from twin.fusion_profile import (
    FusionProfileEngine, FusionProfile, 
    FusionVisualizer, UserPreferences
)
from twin.life_simulator import (
    VirtualLifeSimulator, VirtualLifeScenario,
    EnergyCalculator, FoodRecommender
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class APIRoute:
    GEOCODE = "/api/geocode"
    REVERSE_GEOCODE = "/api/reverse-geocode"
    GENERATE_PROFILE = "/api/profile/generate"
    GET_PROFILE = "/api/profile/<user_id>"
    COMPARE_PROFILES = "/api/profile/compare"
    SIMULATE_TRANSITION = "/api/simulate/transition"
    CALCULATE_ENERGY = "/api/calculate/energy"
    RECOMMEND_FOOD = "/api/recommend/food"
    BOUNDARY_INFO = "/api/boundary/info"
    NEARBY_CITIES = "/api/nearby-cities"


class WebGisDashboard:
    def __init__(self, 
                 app: Optional[Flask] = None,
                 geo_engine: Optional[GeoFenceEngine] = None,
                 fusion_engine: Optional[FusionProfileEngine] = None,
                 simulator: Optional[VirtualLifeSimulator] = None):
        
        self.app = app or Flask(__name__)
        self.geo_engine = geo_engine or GeoFenceEngine(use_geocoding=False)
        self.fusion_engine = fusion_engine or FusionProfileEngine(self.geo_engine)
        self.simulator = simulator or VirtualLifeSimulator(self.geo_engine, self.fusion_engine)
        
        self._user_sessions: Dict[str, Dict[str, Any]] = {}
        self._register_routes()
    
    def _register_routes(self):
        self.app.add_url_rule(
            '/', 'index', self._index, methods=['GET']
        )
        self.app.add_url_rule(
            '/dashboard', 'dashboard', self._dashboard, methods=['GET']
        )
        self.app.add_url_rule(
            '/simulator', 'simulator_page', self._simulator_page, methods=['GET']
        )
        self.app.add_url_rule(
            '/profile', 'profile_page', self._profile_page, methods=['GET']
        )
        
        self.app.add_url_rule(
            APIRoute.GEOCODE, 'api_geocode', self._api_geocode, methods=['GET', 'POST']
        )
        self.app.add_url_rule(
            APIRoute.REVERSE_GEOCODE, 'api_reverse_geocode', self._api_reverse_geocode, methods=['GET', 'POST']
        )
        self.app.add_url_rule(
            APIRoute.GENERATE_PROFILE, 'api_generate_profile', self._api_generate_profile, methods=['POST']
        )
        self.app.add_url_rule(
            APIRoute.GET_PROFILE, 'api_get_profile', self._api_get_profile, methods=['GET']
        )
        self.app.add_url_rule(
            APIRoute.COMPARE_PROFILES, 'api_compare_profiles', self._api_compare_profiles, methods=['POST']
        )
        self.app.add_url_rule(
            APIRoute.SIMULATE_TRANSITION, 'api_simulate_transition', self._api_simulate_transition, methods=['POST']
        )
        self.app.add_url_rule(
            APIRoute.CALCULATE_ENERGY, 'api_calculate_energy', self._api_calculate_energy, methods=['POST']
        )
        self.app.add_url_rule(
            APIRoute.RECOMMEND_FOOD, 'api_recommend_food', self._api_recommend_food, methods=['POST']
        )
        self.app.add_url_rule(
            APIRoute.BOUNDARY_INFO, 'api_boundary_info', self._api_boundary_info, methods=['GET']
        )
        self.app.add_url_rule(
            APIRoute.NEARBY_CITIES, 'api_nearby_cities', self._api_nearby_cities, methods=['GET']
        )
    
    def _index(self):
        return render_template('twin/index.html')
    
    def _dashboard(self):
        return render_template('twin/dashboard.html')
    
    def _simulator_page(self):
        return render_template('twin/simulator.html')
    
    def _profile_page(self):
        return render_template('twin/profile.html')
    
    def _api_geocode(self):
        try:
            if request.method == 'POST':
                data = request.get_json() or {}
                query = data.get('query', '')
            else:
                query = request.args.get('query', '')
            
            if not query:
                return jsonify({
                    "success": False,
                    "error": "Query parameter is required"
                }), 400
            
            location = self.geo_engine.geocode(query)
            
            if not location:
                return jsonify({
                    "success": False,
                    "error": f"Could not find location: {query}"
                }), 404
            
            return jsonify({
                "success": True,
                "data": location.to_dict()
            })
            
        except Exception as e:
            logger.error(f"Geocoding error: {e}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def _api_reverse_geocode(self):
        try:
            if request.method == 'POST':
                data = request.get_json() or {}
                lat = data.get('lat')
                lng = data.get('lng')
            else:
                lat = request.args.get('lat', type=float)
                lng = request.args.get('lng', type=float)
            
            if lat is None or lng is None:
                return jsonify({
                    "success": False,
                    "error": "Latitude and longitude are required"
                }), 400
            
            from twin.geo_fence import GeoCoordinate
            coord = GeoCoordinate(lat, lng)
            location = self.geo_engine.reverse_geocode(coord)
            
            if not location:
                return jsonify({
                    "success": False,
                    "error": f"Could not find location for coordinates: {lat}, {lng}"
                }), 404
            
            return jsonify({
                "success": True,
                "data": location.to_dict()
            })
            
        except Exception as e:
            logger.error(f"Reverse geocoding error: {e}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def _api_generate_profile(self):
        try:
            data = request.get_json() or {}
            
            user_id = data.get('user_id', f"user_{datetime.now().strftime('%Y%m%d%H%M%S')}")
            home_city = data.get('home_city')
            current_city = data.get('current_city')
            
            preferences_data = data.get('preferences', {})
            preferences = UserPreferences(
                food_sweet_ratio=preferences_data.get('food_sweet_ratio', 0.5),
                food_salty_ratio=preferences_data.get('food_salty_ratio', 0.5),
                food_spicy_ratio=preferences_data.get('food_spicy_ratio', 0.5),
                food_light_ratio=preferences_data.get('food_light_ratio', 0.5),
                dialect_usage_frequency=preferences_data.get('dialect_usage_frequency', 0.3)
            )
            
            profile = self.fusion_engine.generate_profile(
                user_id=user_id,
                home_city=home_city,
                current_city=current_city,
                preferences=preferences
            )
            
            gauge_data = FusionVisualizer.create_fusion_gauge_data(profile)
            
            return jsonify({
                "success": True,
                "data": {
                    "profile": profile.to_dict(),
                    "gauge_visualization": gauge_data,
                    "fusion_percentage": profile.fusion_percentage
                }
            })
            
        except Exception as e:
            logger.error(f"Profile generation error: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def _api_get_profile(self, user_id: str):
        try:
            profile = self.fusion_engine.get_profile(user_id)
            
            if not profile:
                return jsonify({
                    "success": False,
                    "error": f"Profile not found for user: {user_id}"
                }), 404
            
            gauge_data = FusionVisualizer.create_fusion_gauge_data(profile)
            
            return jsonify({
                "success": True,
                "data": {
                    "profile": profile.to_dict(),
                    "gauge_visualization": gauge_data
                }
            })
            
        except Exception as e:
            logger.error(f"Get profile error: {e}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def _api_compare_profiles(self):
        try:
            data = request.get_json() or {}
            user_id1 = data.get('user_id1')
            user_id2 = data.get('user_id2')
            
            if not user_id1 or not user_id2:
                return jsonify({
                    "success": False,
                    "error": "Both user_id1 and user_id2 are required"
                }), 400
            
            profile1 = self.fusion_engine.get_profile(user_id1)
            profile2 = self.fusion_engine.get_profile(user_id2)
            
            if not profile1 or not profile2:
                missing = []
                if not profile1:
                    missing.append(user_id1)
                if not profile2:
                    missing.append(user_id2)
                return jsonify({
                    "success": False,
                    "error": f"Profiles not found: {', '.join(missing)}"
                }), 404
            
            comparison = self.fusion_engine.compare_profiles(profile1, profile2)
            
            return jsonify({
                "success": True,
                "data": {
                    "comparison": comparison,
                    "profile1_summary": {
                        "user_id": profile1.user_id,
                        "fusion_score": profile1.fusion_score,
                        "fusion_level": profile1.fusion_level.value
                    },
                    "profile2_summary": {
                        "user_id": profile2.user_id,
                        "fusion_score": profile2.fusion_score,
                        "fusion_level": profile2.fusion_level.value
                    }
                }
            })
            
        except Exception as e:
            logger.error(f"Compare profiles error: {e}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def _api_simulate_transition(self):
        try:
            data = request.get_json() or {}
            
            user_id = data.get('user_id', f"sim_{datetime.now().strftime('%Y%m%d%H%M%S')}")
            source_city = data.get('source_city')
            target_city = data.get('target_city')
            
            if not source_city or not target_city:
                return jsonify({
                    "success": False,
                    "error": "Both source_city and target_city are required"
                }), 400
            
            preferences_data = data.get('preferences', {})
            preferences = UserPreferences(
                food_sweet_ratio=preferences_data.get('food_sweet_ratio', 0.5),
                food_salty_ratio=preferences_data.get('food_salty_ratio', 0.5),
                food_spicy_ratio=preferences_data.get('food_spicy_ratio', 0.5),
                food_light_ratio=preferences_data.get('food_light_ratio', 0.5),
                dialect_usage_frequency=preferences_data.get('dialect_usage_frequency', 0.3)
            )
            
            scenario = self.simulator.simulate_transition(
                user_id=user_id,
                source_city=source_city,
                target_city=target_city,
                preferences=preferences
            )
            
            scenario_dict = {
                "scenario_id": scenario.scenario_id,
                "scenario_type": scenario.scenario_type,
                "title": scenario.title,
                "description": scenario.description,
                "source_location": scenario.source_location.to_dict(),
                "target_location": scenario.target_location.to_dict(),
                "energy_impact": scenario.energy_impact,
                "food_recommendations": [
                    {
                        "dish_name": rec.dish_name,
                        "category": rec.category,
                        "adaptability_score": rec.adaptability_score,
                        "reason": rec.reason,
                        "ingredients": rec.ingredients,
                        "difficulty_level": rec.difficulty_level
                    }
                    for rec in scenario.food_recommendations
                ],
                "lifestyle_adaptations": scenario.lifestyle_adaptations,
                "cultural_tips": scenario.cultural_tips,
                "estimated_adaptation_days": scenario.estimated_adaptation_days,
                "difficulty_level": scenario.difficulty_level
            }
            
            return jsonify({
                "success": True,
                "data": scenario_dict
            })
            
        except Exception as e:
            logger.error(f"Simulation error: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def _api_calculate_energy(self):
        try:
            data = request.get_json() or {}
            
            from twin.life_simulator import (
                EnergyUsageProfile, HeatingType, CoolingType,
                RegionalEnergyBaseline
            )
            
            source_region_str = data.get('source_region', 'north')
            target_region_str = data.get('target_region', 'south')
            
            source_region = RegionType(source_region_str) if source_region_str in [r.value for r in RegionType] else RegionType.NORTH
            target_region = RegionType(target_region_str) if target_region_str in [r.value for r in RegionType] else RegionType.SOUTH
            
            custom_source_profile = data.get('source_profile')
            custom_target_profile = data.get('target_profile')
            
            if custom_source_profile:
                source_profile = EnergyUsageProfile(
                    heating_days_per_year=custom_source_profile.get('heating_days', 120),
                    heating_hours_per_day=custom_source_profile.get('heating_hours', 16),
                    heating_power_kw=custom_source_profile.get('heating_power', 2.5),
                    cooling_days_per_year=custom_source_profile.get('cooling_days', 60),
                    cooling_hours_per_day=custom_source_profile.get('cooling_hours', 8),
                    cooling_power_kw=custom_source_profile.get('cooling_power', 1.5),
                    electricity_price_per_kwh=custom_source_profile.get('electricity_price', 0.6),
                    heating_type=HeatingType(custom_source_profile.get('heating_type', 'air_conditioner')),
                    cooling_type=CoolingType(custom_source_profile.get('cooling_type', 'air_conditioner'))
                )
            else:
                source_profile = RegionalEnergyBaseline.get_baseline(source_region)
            
            if custom_target_profile:
                target_profile = EnergyUsageProfile(
                    heating_days_per_year=custom_target_profile.get('heating_days', 30),
                    heating_hours_per_day=custom_target_profile.get('heating_hours', 4),
                    heating_power_kw=custom_target_profile.get('heating_power', 1.5),
                    cooling_days_per_year=custom_target_profile.get('cooling_days', 150),
                    cooling_hours_per_day=custom_target_profile.get('cooling_hours', 12),
                    cooling_power_kw=custom_target_profile.get('cooling_power', 2.0),
                    electricity_price_per_kwh=custom_target_profile.get('electricity_price', 0.6),
                    heating_type=HeatingType(custom_target_profile.get('heating_type', 'air_conditioner')),
                    cooling_type=CoolingType(custom_target_profile.get('cooling_type', 'air_conditioner'))
                )
            else:
                target_profile = RegionalEnergyBaseline.get_baseline(target_region)
            
            source_is_central = data.get('source_is_central_heating', source_region == RegionType.NORTH)
            target_is_central = data.get('target_is_central_heating', target_region == RegionType.NORTH)
            
            comparison = EnergyCalculator.compare_energy_costs(
                source_profile, target_profile,
                source_is_central, target_is_central
            )
            
            return jsonify({
                "success": True,
                "data": {
                    "source_region": source_region.value,
                    "target_region": target_region.value,
                    "comparison": comparison
                }
            })
            
        except Exception as e:
            logger.error(f"Energy calculation error: {e}")
            import traceback
            traceback.print_exc()
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def _api_recommend_food(self):
        try:
            data = request.get_json() or {}
            
            source_region_str = data.get('source_region', 'south')
            target_region_str = data.get('target_region', 'north')
            
            source_region = RegionType(source_region_str) if source_region_str in [r.value for r in RegionType] else RegionType.SOUTH
            target_region = RegionType(target_region_str) if target_region_str in [r.value for r in RegionType] else RegionType.NORTH
            
            preferences_data = data.get('preferences', {})
            preferences = UserPreferences(
                food_sweet_ratio=preferences_data.get('food_sweet_ratio', 0.5),
                food_salty_ratio=preferences_data.get('food_salty_ratio', 0.5),
                food_spicy_ratio=preferences_data.get('food_spicy_ratio', 0.5),
                food_light_ratio=preferences_data.get('food_light_ratio', 0.5)
            )
            
            limit = data.get('limit', 10)
            
            recommendations = FoodRecommender.recommend_for_transition(
                source_region, target_region, preferences, limit
            )
            
            result = {
                "source_region": source_region.value,
                "target_region": target_region.value,
                "must_try": [
                    {
                        "dish_name": rec.dish_name,
                        "category": rec.category,
                        "adaptability_score": rec.adaptability_score,
                        "reason": rec.reason,
                        "ingredients": rec.ingredients,
                        "difficulty_level": rec.difficulty_level
                    }
                    for rec in recommendations.get("must_try", [])
                ],
                "bridge_foods": [
                    {
                        "dish_name": rec.dish_name,
                        "category": rec.category,
                        "adaptability_score": rec.adaptability_score,
                        "reason": rec.reason,
                        "ingredients": rec.ingredients,
                        "difficulty_level": rec.difficulty_level
                    }
                    for rec in recommendations.get("bridge_foods", [])
                ],
                "adaptable_recipes": recommendations.get("adaptable", []),
                "tips": recommendations.get("tips", [])
            }
            
            return jsonify({
                "success": True,
                "data": result
            })
            
        except Exception as e:
            logger.error(f"Food recommendation error: {e}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def _api_boundary_info(self):
        try:
            boundary_info = self.geo_engine.get_region_boundary_info()
            
            return jsonify({
                "success": True,
                "data": boundary_info
            })
            
        except Exception as e:
            logger.error(f"Boundary info error: {e}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def _api_nearby_cities(self):
        try:
            city = request.args.get('city')
            radius_km = request.args.get('radius', 200, type=float)
            
            if not city:
                return jsonify({
                    "success": False,
                    "error": "City parameter is required"
                }), 400
            
            location = self.geo_engine.geocode(city)
            if not location:
                return jsonify({
                    "success": False,
                    "error": f"Could not find location: {city}"
                }), 404
            
            from twin.geo_fence import GeoFenceSimulator
            simulator = GeoFenceSimulator(self.geo_engine)
            nearby = simulator.get_nearby_cities(location, radius_km)
            
            return jsonify({
                "success": True,
                "data": {
                    "center_city": city,
                    "center_location": location.to_dict(),
                    "radius_km": radius_km,
                    "nearby_cities": nearby
                }
            })
            
        except Exception as e:
            logger.error(f"Nearby cities error: {e}")
            return jsonify({
                "success": False,
                "error": str(e)
            }), 500
    
    def run(self, host: str = '0.0.0.0', port: int = 5001, debug: bool = True):
        logger.info(f"Starting WebGIS Dashboard on http://{host}:{port}")
        self.app.run(host=host, port=port, debug=debug)


def create_twin_app(config: Optional[Dict] = None) -> Flask:
    config = config or {}
    
    dashboard = WebGisDashboard()
    
    return dashboard.app


if __name__ == "__main__":
    dashboard = WebGisDashboard()
    dashboard.run(port=5001)
