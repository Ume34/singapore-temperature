import requests
import pandas as pd
from datetime import datetime, timedelta

# ▼ 抽出したい期間を設定
start_date = datetime(2025, 9, 21)
end_date = datetime(2025, 9, 24)   # この日まで含む

base_url = "https://api-open.data.gov.sg/v2/real-time/api/air-temperature"
all_records = []

# ▼ 1日ずつデータを取得
current_date = start_date
while current_date <= end_date:
    date_str = current_date.strftime("%Y-%m-%d")
    print(f"📅 {date_str} のデータを取得中...")
    pagination_token = None

    while True:
        url = f"{base_url}?date={date_str}"
        if pagination_token:
            url += f"&paginationToken={pagination_token}"

        res = requests.get(url)
        res.raise_for_status()
        data = res.json()

        if "data" not in data or "readings" not in data["data"]:
            break

        for reading in data["data"]["readings"]:
            ts = reading["timestamp"]
            for item in reading["data"]:
                all_records.append({
                    "date": date_str,
                    "timestamp": ts,
                    "stationId": item["stationId"],
                    "value_C": item["value"]
                })

        pagination_token = data["data"].get("paginationToken")
        if not pagination_token:
            break

    current_date += timedelta(days=1)

# ▼ DataFrame にまとめる
df = pd.DataFrame(all_records)
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values(["stationId", "timestamp"])

# ▼ CSV 出力
output_file = "singapore_air_temperature_2025-09-21_to_2025-09-24.csv"
df.to_csv(output_file, index=False, encoding="utf-8-sig")
print(f"✅ データ抽出完了: {output_file}")
