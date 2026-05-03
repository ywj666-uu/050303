import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"
STATIC_DIR = BASE_DIR / "web" / "static"
TEMPLATES_DIR = BASE_DIR / "web" / "templates"

for dir_path in [DATA_DIR, RESULTS_DIR, STATIC_DIR, TEMPLATES_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

PROVINCES_SOUTH = [
    "广东省", "广西壮族自治区", "海南省", "福建省", "台湾省",
    "香港特别行政区", "澳门特别行政区", "浙江省", "江苏省",
    "上海市", "安徽省", "湖北省", "湖南省", "江西省",
    "重庆市", "四川省", "贵州省", "云南省", "西藏自治区"
]

PROVINCES_NORTH = [
    "北京市", "天津市", "河北省", "山西省", "内蒙古自治区",
    "辽宁省", "吉林省", "黑龙江省", "山东省", "河南省",
    "陕西省", "甘肃省", "青海省", "宁夏回族自治区", "新疆维吾尔自治区"
]

CITIES_SOUTH = [
    "广州", "深圳", "上海", "杭州", "南京", "苏州", "武汉",
    "长沙", "成都", "重庆", "昆明", "贵阳", "南宁", "福州",
    "厦门", "合肥", "南昌", "海口", "三亚"
]

CITIES_NORTH = [
    "北京", "天津", "石家庄", "太原", "呼和浩特", "沈阳",
    "大连", "长春", "哈尔滨", "济南", "青岛", "郑州",
    "西安", "兰州", "西宁", "银川", "乌鲁木齐"
]

FOOD_CATEGORIES = {
    "sweet": ["甜粽子", "汤圆", "甜豆花", "糖醋里脊", "拔丝地瓜", "蜜饯", "糖水"],
    "salty": ["咸粽子", "咸豆花", "油条", "酱肉", "咸鸭蛋", "腌菜", "酱菜"],
    "spicy": ["火锅", "麻辣烫", "小龙虾", "麻辣香锅", "剁椒鱼头"],
    "light": ["粤菜", "早茶", "白切鸡", "清蒸鱼", "糖水"]
}

CLIMATE_DATA = {
    "north": {
        "winter_temp_avg": -5,
        "summer_temp_avg": 28,
        "heating_days": 120,
        "avg_heating_cost": 2500
    },
    "south": {
        "winter_temp_avg": 10,
        "summer_temp_avg": 32,
        "heating_days": 0,
        "avg_heating_cost": 500
    }
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
}

REQUEST_TIMEOUT = 30
MAX_RETRIES = 3
DELAY_BETWEEN_REQUESTS = 2

DATABASE_CONFIG = {
    "type": "sqlite",
    "path": DATA_DIR / "north_south.db"
}

VISUALIZATION_CONFIG = {
    "figure_size": (12, 8),
    "dpi": 100,
    "colors": {
        "north": "#4e79a7",
        "south": "#f28e2c",
        "neutral": "#59a14f"
    }
}

MAP_CENTER = [35.8617, 104.1954]
MAP_ZOOM = 4
