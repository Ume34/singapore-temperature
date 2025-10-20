import requests
import pandas as pd

date = "2025-09-21"
base_url = "https://api-open.data.gov.sg/v2/real-time/api/air-temperature"
all_records = []
pagination_token = None

while True:
    url = f"{base_url}?date={date}"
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
                "timestamp": ts,
                "stationId": item["stationId"],
                "value_C": item["value"]
            })

    pagination_token = data["data"].get("paginationToken")
    if not pagination_token:
        break

df = pd.DataFrame(all_records)
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values(["stationId", "timestamp"])
df.to_csv("singapore_air_temperature_2025-09-21.csv", index=False)

print("✅ データ抽出完了。リポジトリ内にCSVファイルが保存されます。")
