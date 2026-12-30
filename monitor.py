import os
import json
import requests
from bs4 import BeautifulSoup

URL = "https://ps5.ddguide.tw/"
STATE_FILE = "state.json"
WEBHOOK = os.environ.get("DISCORD_WEBHOOK")

AVAILABLE = {"可購買", "預購"}


def get_products():
    response = requests.get(
        URL,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=30
    )
    response.encoding = "utf-8"
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    tables = soup.find_all("table")

    if not tables:
        raise Exception("找不到庫存表格")

    products = {}

    table = tables[0]

    for row in table.find_all("tr")[1:]:
        cells = row.find_all(["th", "td"])

        if len(cells) < 6:
            continue

        status = cells[0].get_text(" ", strip=True)
        name = cells[1].get_text(" ", strip=True)
        store = cells[2].get_text(" ", strip=True)
        price = cells[3].get_text(" ", strip=True)

        link_tag = cells[5].find("a", href=True)

        if not link_tag:
            continue

        link = link_tag["href"]

        if not link.startswith("http"):
            continue

        if "PS5" not in name.upper() and "PLAYSTATION" not in name.upper():
            continue

        products[link] = {
            "status": status,
            "name": name,
            "store": store,
            "price": price,
            "link": link
        }

    if not products:
        raise Exception("沒有讀取到任何 PS5 商品，停止更新")

    return products


def load_state():
    if not os.path.exists(STATE_FILE):
        return None

    with open(STATE_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_state(products):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)


def send_discord(items):
    if not WEBHOOK:
        raise Exception("找不到 DISCORD_WEBHOOK")

    message = "🎮 **PS5 補貨通知！**\n\n"

    for item in items:
        message += (
            f"🟢 **{item['status']}**\n"
            f"商品：{item['name']}\n"
            f"通路：{item['store']}\n"
            f"價格：{item['price']}\n"
            f"購買連結：{item['link']}\n\n"
        )

    response = requests.post(
        WEBHOOK,
        json={"content": message[:1900]},
        timeout=20
    )
    response.raise_for_status()


def main():
    products = get_products()
    old_state = load_state()

    print(f"成功讀取 {len(products)} 個 PS5 商品")

    if old_state is None:
        save_state(products)
        print("第一次執行：已建立庫存基準，不發送通知")
        return

    notifications = []

    for link, item in products.items():
        old_item = old_state.get(link, {})
        old_status = old_item.get("status", "")

        if item["status"] in AVAILABLE and old_status not in AVAILABLE:
            notifications.append(item)

    if notifications:
        send_discord(notifications)
        print(f"已發送 {len(notifications)} 個補貨通知")
    else:
        print("目前沒有新的補貨")

    save_state(products)


if __name__ == "__main__":
    main()
