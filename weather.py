import requests
import xmltodict
from datetime import datetime, timedelta
import pytz

JST = pytz.timezone("Asia/Tokyo")

# 都道府県コードなどの簡易マップ（必要に応じて追加）
AREA_CODES = {
    "彦根": "250000",
    "東京": "130000",
    "大阪": "270000",
    # 他の地域も追加可能
}

def get_weather(city_name: str):
    area_code = AREA_CODES.get(city_name)
    if not area_code:
        return f"{city_name} の位置情報が見つかりませんでした。"

    # 気象庁のXMLデータ
    url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{area_code}.xml"
    try:
        res = requests.get(url)
        res.raise_for_status()
    except Exception:
        return "天気情報の取得に失敗しました。"

    data = xmltodict.parse(res.content)
    
    # 今日・明日の天気
    forecast_list = data["weatherforecast"]["pref"]["area"]["timeSeries"]

    # 温度情報
    temps = forecast_list[0]["temp"]  # temp[0]が最低/最高
    # 降水確率情報（1時間ごと）
    pops = forecast_list[1]["chanceOfRain"]["period"]

    now = datetime.now(JST)
    today = now.date()
    tomorrow = today + timedelta(days=1)

    msg = f"{city_name} の天気情報:\n"

    # 今日・明日の最高/最低気温
    for day in [today, tomorrow]:
        if day == today:
            label = "今日"
        else:
            label = "明日"
        try:
            temp_min = temps["min"]["value"][0]
            temp_max = temps["max"]["value"][0]
            msg += f"{label}の最高気温: {temp_max}°C, 最低気温: {temp_min}°C\n"
        except Exception:
            msg += f"{label}の温度情報はありません。\n"

    # 1時間ごとの降水確率（最大12時間）
    msg += "\n1時間ごとの降水確率:\n"
    for idx, period in enumerate(pops[:12]):
        start_time = period["@datetime"]
        pop_value = period["value"]
        msg += f"{start_time[-5:]}: {pop_value}%\n"

    return msg
