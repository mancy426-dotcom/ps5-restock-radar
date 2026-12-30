import requests

url = "https://ps5.ddguide.tw/"

try:
    response = requests.get(url, timeout=20)
    print("連線成功！")
    print("HTTP 狀態：", response.status_code)
    print("網頁內容長度：", len(response.text))
except Exception as e:
    print("連線失敗：", e)
