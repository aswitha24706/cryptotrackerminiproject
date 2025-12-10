from selenium import webdriver
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import pandas as pd
import time
from datetime import datetime
import os
# Browser Options
options = webdriver.ChromeOptions()
options.add_argument('--headless=new')
options.add_argument('--disable-gpu')
options.add_argument('--no-sandbox')
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
# Open Website
driver.get("https://coinmarketcap.com")
time.sleep(15)  # wait for page to load completely
# Scrape Table Rows
rows = driver.find_elements(By.XPATH, "//tbody/tr")
data = []
for row in rows:
    try:
        coin = row.find_element(By.XPATH, ".//td[3]//p").text
        price = row.find_element(By.XPATH, ".//td[4]//span").text
        change = row.find_element(By.XPATH, ".//td[5]//span").text
        market_cap = row.find_element(By.XPATH, ".//td[9]//p").text

        data.append({
            "coin": coin,
            "price": price,
            "24H Change": change,
            "Market Cap": market_cap
        })
    except:
        continue
driver.quit()
# Convert to DataFrame
df = pd.DataFrame(data)
# Clean numeric fields
df["price"] = df["price"].str.replace("$", "").str.replace(",", "").astype(float)
df["24H Change"] = df["24H Change"].str.replace("%", "").astype(float)
# Filtering
filter_price = df[df["price"] > 100]
filter_gainers = df[df["24H Change"] > 0]
top_gainer = df.loc[df["24H Change"].idxmax()]
# Save Main CSV
df.to_csv("crypto_prices.csv", index=False)
print("Saved latest data → crypto_prices.csv")
# Append to Historical CSV
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
df["timestamp"] = timestamp
history_file = "crypto_history.csv"
if os.path.exists(history_file):
    df.to_csv(history_file, mode='a', header=False, index=False)
else:
    df.to_csv(history_file, index=False)

print("Appended to history file → crypto_history.csv")
# Print Analytics
print("\nCoins with price > 100:\n", filter_price)
print("\nPositive 24H gainers:\n", filter_gainers)
print("\nTop Gainer:\n", top_gainer)
