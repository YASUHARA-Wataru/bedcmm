import pandas as pd
import requests

# 1. 設定（2025年1月1日〜2025年12月31日）
article = "Toe"
start_date = "20250101"
end_date = "20251231"

# 2. User-Agentの設定
headers = {
    "User-Agent": "PeriodicityAnalysisLab/1.0 (https://github.com/YASUHARA-Wataru/Periodicity_Analysis_Lab)"
}

# 3. API URLの構築
url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/ja.wikipedia/all-access/all-agents/{article}/daily/{start_date}/{end_date}"

# 4. データ取得
response = requests.get(url, headers=headers)

if response.status_code == 200:
    data = response.json()
    items = data["items"]
    df = pd.DataFrame(items)

    # 【修正箇所】 format を "%Y%m%d" に変更
    df["timestamp"] = pd.to_datetime(df["timestamp"].str[:8], format="%Y%m%d")
    df = df[["timestamp", "views"]]
    df["time (day)"] = (df["timestamp"] - df["timestamp"].iloc[0]).dt.days.astype(int)
    print(f"データ取得件数: {len(df)} 件")
    print(df.head())
    print(df.tail())
    df[["time (day)","views"]].to_csv("./data/csv/toe_wikipedia_views.csv",index=False)
else:
    print(f"エラーが発生しました。 Status Code: {response.status_code}")