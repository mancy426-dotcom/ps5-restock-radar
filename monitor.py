import requests
from bs4 import BeautifulSoup

url = "https://ps5.ddguide.tw/"

response = requests.get(
    url,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30
)

response.encoding = "utf-8"

soup = BeautifulSoup(response.text, "html.parser")

print("網頁標題：", soup.title.get_text(strip=True))

for index, table in enumerate(soup.find_all("table")):
    print(f"\n===== 第 {index + 1} 個表格 =====")

    for row in table.find_all("tr")[:15]:
        cells = row.find_all(["th", "td"])
        values = [cell.get_text(" ", strip=True) for cell in cells]

        if values:
            print(" | ".join(values))

            for link in row.find_all("a", href=True):
                print("商品連結：", link["href"])

print("\n測試完成")
