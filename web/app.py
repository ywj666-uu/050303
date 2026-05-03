from flask import Flask, render_template, jsonify, request
from pathlib import Path
import json
import sys
import os

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config.settings import DATA_DIR, RESULTS_DIR, STATIC_DIR, TEMPLATES_DIR

app = Flask(__name__, 
            static_folder=str(STATIC_DIR),
            template_folder=str(TEMPLATES_DIR))

analysis_results = {}
visualization_paths = {}

def load_analysis_results():
    global analysis_results
    
    results = {}
    
    food_results_path = RESULTS_DIR / "food_analysis_results.json"
    if food_results_path.exists():
        with open(food_results_path, 'r', encoding='utf-8') as f:
            results["food"] = json.load(f)
    
    climate_results_path = RESULTS_DIR / "climate_analysis_results.json"
    if climate_results_path.exists():
        with open(climate_results_path, 'r', encoding='utf-8') as f:
            results["climate"] = json.load(f)
    
    culture_results_path = RESULTS_DIR / "culture_analysis_results.json"
    if culture_results_path.exists():
        with open(culture_results_path, 'r', encoding='utf-8') as f:
            results["culture"] = json.load(f)
    
    analysis_results = results
    return results

def load_visualization_info():
    global visualization_paths
    
    viz_dir = STATIC_DIR / "visualizations"
    
    paths = {
        "heatmap": "",
        "heating_chart": "",
        "food_radar": "",
        "consumption_chart": "",
        "energy_chart": "",
        "festival_chart": "",
        "dialect_chart": ""
    }
    
    if viz_dir.exists():
        for file in viz_dir.iterdir():
            if "sweet_salty_heatmap" in file.name:
                paths["heatmap"] = f"/static/visualizations/{file.name}"
            elif "heating_comparison" in file.name:
                paths["heating_chart"] = f"/static/visualizations/{file.name}"
            elif "food_preference_radar" in file.name:
                paths["food_radar"] = f"/static/visualizations/{file.name}"
            elif "consumption_comparison" in file.name:
                paths["consumption_chart"] = f"/static/visualizations/{file.name}"
            elif "energy_consumption" in file.name:
                paths["energy_chart"] = f"/static/visualizations/{file.name}"
            elif "festival_comparison" in file.name:
                paths["festival_chart"] = f"/static/visualizations/{file.name}"
            elif "dialect_diversity" in file.name:
                paths["dialect_chart"] = f"/static/visualizations/{file.name}"
    
    visualization_paths = paths
    return paths

@app.route('/')
def index():
    load_analysis_results()
    load_visualization_info()
    
    summary_stats = {
        "total_cities_analyzed": 0,
        "data_sources": ["社交媒体", "电商平台", "生活服务"],
        "analysis_dimensions": ["饮食口味", "消费习惯", "气候适应", "语言文化"]
    }
    
    if "food" in analysis_results and "sweet_salty_preferences" in analysis_results["food"]:
        city_data = analysis_results["food"]["sweet_salty_preferences"].get("city_level_data", [])
        summary_stats["total_cities_analyzed"] = len(city_data)
    
    return render_template('index.html', 
                         summary=summary_stats,
                         viz_paths=visualization_paths,
                         analysis_results=analysis_results)

@app.route('/api/summary')
def api_summary():
    load_analysis_results()
    
    summary = {
        "food": {},
        "climate": {},
        "culture": {},
        "timestamp": ""
    }
    
    if "food" in analysis_results:
        food_data = analysis_results["food"].get("sweet_salty_preferences", {})
        regional = food_data.get("regional_summary", {})
        summary["food"] = {
            "south_sweet_ratio": regional.get("south", {}).get("sweet_ratio_avg", 0),
            "north_sweet_ratio": regional.get("north", {}).get("sweet_ratio_avg", 0),
            "south_salty_ratio": regional.get("south", {}).get("salty_ratio_avg", 0),
            "north_salty_ratio": regional.get("north", {}).get("salty_ratio_avg", 0)
        }
    
    if "climate" in analysis_results:
        climate_data = analysis_results["climate"].get("heating_methods", {})
        regional = climate_data.get("regional_comparison", {})
        summary["climate"] = {
            "north_heating_cost": regional.get("north", {}).get("avg_heating_cost_per_season", 0),
            "south_heating_cost": regional.get("south", {}).get("avg_heating_cost_per_season", 0),
            "north_heating_days": regional.get("north", {}).get("heating_days", 0),
            "south_heating_days": regional.get("south", {}).get("heating_days", 0)
        }
    
    if "culture" in analysis_results:
        culture_data = analysis_results["culture"].get("dialect_usage", {})
        diversity = culture_data.get("dialect_diversity_index", {})
        summary["culture"] = {
            "south_diversity": diversity.get("south", 0),
            "north_diversity": diversity.get("north", 0)
        }
        summary["timestamp"] = culture_data.get("timestamp", "")
    
    return jsonify(summary)

@app.route('/api/food')
def api_food():
    load_analysis_results()
    
    if "food" in analysis_results:
        return jsonify(analysis_results["food"])
    
    return jsonify({"error": "Food analysis data not available"})

@app.route('/api/climate')
def api_climate():
    load_analysis_results()
    
    if "climate" in analysis_results:
        return jsonify(analysis_results["climate"])
    
    return jsonify({"error": "Climate analysis data not available"})

@app.route('/api/culture')
def api_culture():
    load_analysis_results()
    
    if "culture" in analysis_results:
        return jsonify(analysis_results["culture"])
    
    return jsonify({"error": "Culture analysis data not available"})

@app.route('/food')
def food_page():
    load_analysis_results()
    load_visualization_info()
    
    food_data = analysis_results.get("food", {})
    
    return render_template('food.html',
                         food_data=food_data,
                         viz_paths=visualization_paths)

@app.route('/climate')
def climate_page():
    load_analysis_results()
    load_visualization_info()
    
    climate_data = analysis_results.get("climate", {})
    
    return render_template('climate.html',
                         climate_data=climate_data,
                         viz_paths=visualization_paths)

@app.route('/culture')
def culture_page():
    load_analysis_results()
    load_visualization_info()
    
    culture_data = analysis_results.get("culture", {})
    
    return render_template('culture.html',
                         culture_data=culture_data,
                         viz_paths=visualization_paths)

@app.route('/consumption')
def consumption_page():
    load_analysis_results()
    load_visualization_info()
    
    ecommerce_data_path = DATA_DIR / "ecommerce_data.json"
    ecommerce_data = []
    if ecommerce_data_path.exists():
        with open(ecommerce_data_path, 'r', encoding='utf-8') as f:
            ecommerce_data = json.load(f)
    
    return render_template('consumption.html',
                         ecommerce_data=ecommerce_data,
                         viz_paths=visualization_paths)

@app.route('/about')
def about_page():
    return render_template('about.html')

if __name__ == '__main__':
    load_analysis_results()
    load_visualization_info()
    app.run(debug=True, host='0.0.0.0', port=5000)
