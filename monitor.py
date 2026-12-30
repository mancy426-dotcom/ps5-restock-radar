import requests
from bs4 import BeautifulSoup

url = "https://ps5.ddguide.tw/"

response = requests.get(
    url,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30
)

response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

print("網頁標題：", soup.title.get_text(strip=True) if soup.title else "未找到")

for table in soup.find_all("table"):
    print("找到表格！")
    print(table.get_text(" ", strip=True)[:2000])

print("測試完成")
