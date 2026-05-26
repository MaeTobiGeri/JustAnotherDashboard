import sys
import requests
import random
import getpass
import platform
import psutil
import os
import json
from datetime import datetime
from term_image.image import from_file

welcomeArrayConditionalWeatherGeneral = ["have a great day!", "great to see you back", "what are we going to do today?"]
welcomeArrayConditionalWeatherHot = ["The weather is great today isn't it?", "it's hot today", "I am sweating all day :D"]
welcomeArrayConditionalWeatherCold = ["it's freezing today isn't it?", "I am freezing", "perfect work time isn't it?"]

def LoadConfig():
    base_config_dir = os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config"))
    config_dir = os.path.join(base_config_dir, "JustAnotherDashboard")
    config_file = os.path.join(config_dir, "config.json")

    default_config = {
        "user": {
            "image_path": "/home/Lava-user/wallpaper/Test.jpg",
            "image_width": 40
        },
        "weather": {
            "api_key": "ceb2674f6e7736fe3401f739c20aada0",
            "city": "Kiel",
            "autoLocate": False
        },
        "theme": {
            "use_pywal": True
        }
    }

    if not os.path.exists(config_file):
        os.makedirs(config_dir, exist_ok=True)
        with open(config_file, "w") as file:
            json.dump(default_config, file, indent=4)
        return default_config

    with open(config_file, "r") as file:
        return json.load(file)

def StartUp():
    config = LoadConfig()

    sys.stdout.write("\033[2J\033[1;1H")
    sys.stdout.flush()

    try:
        img_path = config["user"]["image_path"]
        img_width = config["user"]["image_width"]
        img = from_file(img_path, width=img_width)
        sys.stdout.write(str(img))
        sys.stdout.flush()
        image_height = img.rendered_height
        image_width = img.rendered_width
    except Exception as e:
        sys.stdout.write(f"Could not load image: {e}\n")
        image_height = 0
        image_width = 0

    weatherData = GetWeatherData(config["weather"])
    temp_k = weatherData["main"]["temp"]
    temp_c = temp_k - 273.15
    humidity = weatherData["main"]["humidity"]
    description = weatherData["weather"][0]["description"].capitalize()

    match EvaluateCondition(temp_c):
        case 0:
            choice = random.choice(welcomeArrayConditionalWeatherHot)
        case 1:
            choice = random.choice(welcomeArrayConditionalWeatherCold)
        case 2:
            choice = random.choice(welcomeArrayConditionalWeatherGeneral)

    greeting = "Welcome, " + getpass.getuser() + ". " + choice
    divider = "-" * len(greeting)

    current_time = datetime.now().strftime("%A, %b %d, %Y | %H:%M")
    sys_info = platform.system() + " " + platform.release()
    
    cpu_usage = str(psutil.cpu_percent(interval=0.1)) + "%"
    ram = psutil.virtual_memory()
    ram_usage = str(ram.percent) + "%"
    ram_used_gb = f"{ram.used / (1024 ** 3):.1f}GB"
    ram_total_gb = f"{ram.total / (1024 ** 3):.1f}GB"
    ram_string = f"{ram_usage} ({ram_used_gb} / {ram_total_gb})"

    theme = GetThemeColors(config["theme"])
    c_greet = theme["greet"]
    c_icon  = theme["icon"]
    c_label = theme["label"]
    c_val   = theme["value"]
    c_dim   = theme["dim"]
    c_reset = theme["reset"]

    info_lines = [
        f"{c_greet}{greeting}{c_reset}",
        f"{c_dim}{divider}{c_reset}",
        f"{c_icon}   {c_label}Time:      {c_val}{current_time}{c_reset}",
        f"{c_icon}   {c_label}System:    {c_val}{sys_info}{c_reset}",
        f"{c_icon}   {c_label}CPU:       {c_val}{cpu_usage}{c_reset}",
        f"{c_icon}   {c_label}Memory:    {c_val}{ram_string}{c_reset}",
        f"{c_icon}   {c_label}Location:  {c_val}{weatherData['name']}{c_reset}",
        f"{c_icon}   {c_label}Weather:   {c_val}{temp_c:.1f}°C ({description}){c_reset}",
        f"{c_icon}   {c_label}Humidity:  {c_val}{humidity}%{c_reset}"
    ]

    padding = 5
    start_col = image_width + padding + 1

    for i, line in enumerate(info_lines):
        current_row = i + 1
        sys.stdout.write(f"\033[{current_row};{start_col}H")
        sys.stdout.write(line)
    
    final_row = max(image_height, len(info_lines)) + 1 
    sys.stdout.write(f"\033[{final_row};1H\n")
    sys.stdout.flush()

def HexToAnsi(hex_str):
    hex_color = hex_str.replace("#", "")
    if len(hex_color) == 6:
        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            return f"\033[38;2;{r};{g};{b}m"
        except ValueError:
            pass
    return ""

def GetThemeColors(theme_config):
    if theme_config.get("use_pywal", True):
        walCache = os.path.expanduser("~/.cache/wal/colors.json")
        if os.path.exists(walCache):
            try:
                with open(walCache, "r") as file:
                    walData = json.load(file)
                    colors = walData["colors"]
                    
                return {
                    "greet": "\033[1m" + HexToAnsi(colors.get("color4", "#00FFFF")),
                    "icon":  HexToAnsi(colors.get("color6", "#0088FF")),
                    "label": HexToAnsi(colors.get("color5", "#FF00FF")),
                    "value": "\033[1m" + HexToAnsi(colors.get("color7", "#FFFFFF")),
                    "dim":   HexToAnsi(colors.get("color8", "#888888")),
                    "reset": "\033[0m"
                }
            except Exception:
                pass

    return {
        "greet": "\033[96m\033[1m",
        "icon":  "\033[94m",
        "label": "\033[95m",
        "value": "\033[97m\033[1m",
        "dim":   "\033[90m",
        "reset": "\033[0m"
    }

def EvaluateCondition(temp_celsius):
    if temp_celsius > 20:
        return 0
    elif temp_celsius < 5:
        return 1
    else:
        return 2

def GetWeatherData(weather_config):
    if weather_config["autoLocate"] == True:
        response = requests.get('http://ip-api.com/json/')
        data = response.json()        
        if data['status'] == 'success':
            cityName = data['city'] 
    else:
        cityName = weather_config["city"]


    apiKey = weather_config["api_key"]
    baseUrl = "http://api.openweathermap.org/data/2.5/weather"

    completeUrl = baseUrl + "?appid=" + apiKey + "&q=" + cityName
    response = requests.get(completeUrl)
    responseData = response.json()

    if str(responseData.get("cod")) != "404":
        return responseData
    else:
        sys.exit("404 Error - cannot find city requested")

if __name__ == '__main__':
    StartUp()