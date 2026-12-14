import csv
import os
import re
from datetime import datetime, time
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright

URL = "https://fitelite.cz"
CSV_FILE = "obsazenost.csv"

def is_open(now: datetime) -> bool:
    current_time = now.time()
    weekday = now.weekday()  # 0 = Pondělí, ..., 6 = Neděle
    if weekday < 5:  # Po - Pá: 6:00 - 22:00
        return time(6, 0) <= current_time <= time(22, 0)
    else:            # So - Ne: 7:00 - 21:00
        return time(7, 0) <= current_time <= time(21, 0)

def get_occupancy():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(3000)  # Počká 3 sekundy na načtení JavaScriptu
        
        text = page.inner_text("body")
        browser.close()
        
    match = re.search(r"Aktuální obsazenost posilovny\s*(\d+)\s*%", text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    raise ValueError("Nepodařilo se najít údaj o obsazenosti ani po načtení přes prohlížeč.")

def main():
    now = datetime.now(ZoneInfo("Europe/Prague"))
    
    if not is_open(now):
        print(f"Zavřeno ({now.strftime('%Y-%m-%d %H:%M:%S')}). Přeskakuji.")
        return

    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    day_of_week = now.strftime("%A")
    hour = now.hour
    
    occupancy = get_occupancy()
    file_exists = os.path.isfile(CSV_FILE)
    
    with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "day_of_week", "hour", "occupancy_percent"])
        writer.writerow([timestamp, day_of_week, hour, occupancy])
        
    print(f"Uloženo: {timestamp} -> {occupancy}%")

if __name__ == "__main__":
    main()
