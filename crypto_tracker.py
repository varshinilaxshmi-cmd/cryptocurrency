# advanced_crypto_data.py
import requests
import pandas as pd
import matplotlib.pyplot as plt
import time
import os
from datetime import datetime

# -----------------------------------------
# ⚙ SETTINGS
# -----------------------------------------
COINS = ["bitcoin", "ethereum", "dogecoin", "ripple", "litecoin"]
CURRENCY = "usd"
REFRESH_INTERVAL = 20  # seconds
CSV_FILE = "advanced_crypto_data.csv"
HISTORY_LIMIT = 50  # number of points to display on graph

# -----------------------------------------
# 📡 FETCH LIVE PRICES
# -----------------------------------------
def get_prices():
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {"ids": ",".join(COINS), "vs_currencies": CURRENCY}
    response = requests.get(url, params=params, timeout=15)
    data = response.json()
    # safe extraction: if coin missing, set None
    return {coin: (data.get(coin, {}).get(CURRENCY, None)) for coin in COINS}

# -----------------------------------------
# 💾 SAVE TO CSV
# -----------------------------------------
def save_to_csv(timestamp, prices):
    row = {"Time": timestamp.strftime('%Y-%m-%d %H:%M:%S')}
    # flatten prices into row
    for k, v in prices.items():
        row[k] = v
    df = pd.DataFrame([row])
    write_header = not os.path.exists(CSV_FILE)
    df.to_csv(CSV_FILE, mode='a', index=False, header=write_header)

# -----------------------------------------
# 📈 ANALYZE & DISPLAY TABLE
# -----------------------------------------
def show_price_table(prices):
    df = pd.DataFrame(list(prices.items()), columns=["Coin", "Price (USD)"])
    # format price safely
    def fmt(x):
        return f"${x:,.2f}" if (x is not None) else "N/A"
    df["Price (USD)"] = df["Price (USD)"].apply(fmt)
    print("\n===============================")
    print("💰 CURRENT CRYPTOCURRENCY PRICES")
    print("===============================")
    print(df.to_string(index=False))
    print("===============================")

# -----------------------------------------
# 📊 LIVE PLOT MULTIPLE COINS
# -----------------------------------------
def live_plot():
    print("🚀 Starting Advanced Crypto Dashboard...")
    print(f"Tracking {len(COINS)} coins every {REFRESH_INTERVAL} seconds.\n")

    time_data = []
    price_data = {coin: [] for coin in COINS}

    plt.ion()
    fig, ax = plt.subplots(figsize=(10, 6))

    while True:
        try:
            prices = get_prices()
            now = datetime.now()
            save_to_csv(now, prices)
            show_price_table(prices)

            time_data.append(now)
            for coin in COINS:
                price_data[coin].append(prices[coin])

                # Limit data size for smooth plotting
                if len(price_data[coin]) > HISTORY_LIMIT:
                    price_data[coin].pop(0)
            if len(time_data) > HISTORY_LIMIT:
                time_data.pop(0)

            # Update Plot
            ax.clear()
            for coin in COINS:
                # convert None to numpy.nan so plot works
                series = [p if p is not None else float('nan') for p in price_data[coin]]
                ax.plot(time_data, series, marker='o', label=coin.capitalize())

            ax.set_title("📈 Real-Time Cryptocurrency Prices")
            ax.set_xlabel("Time")
            ax.set_ylabel(f"Price ({CURRENCY.upper()})")
            ax.legend(loc="upper left")
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.pause(REFRESH_INTERVAL)

        except KeyboardInterrupt:
            print("\n🛑 Tracking stopped by user.")
            break
        except Exception as e:
            print("⚠ Error:", e)
            time.sleep(5)

# -----------------------------------------
# 📉 HISTORICAL DATA ANALYSIS
# -----------------------------------------
def show_historical_summary():
    if not os.path.exists(CSV_FILE):
        print("\n⚠ No data recorded yet. Run the tracker first.")
        return

    df = pd.read_csv(CSV_FILE)
    print("\n📊 HISTORICAL SUMMARY (from saved CSV data):")
    print("===========================================")
    for coin in COINS:
        if coin in df.columns:
            series = df[coin].dropna()
            if series.empty:
                print(f"\n--- {coin.capitalize()} ---")
                print("No data for this coin yet.")
                continue
            print(f"\n--- {coin.capitalize()} ---")
            print(f"Minimum: ${series.min():,.2f}")
            print(f"Maximum: ${series.max():,.2f}")
            print(f"Average: ${series.mean():,.2f}")
            change = ((series.iloc[-1] - series.iloc[0]) / series.iloc[0]) * 100 if series.iloc[0] != 0 else 0
            print(f"Change over period: {change:.2f}%")
    print("===========================================\n")

# -----------------------------------------
# 🚀 MAIN MENU
# -----------------------------------------
def main_menu():
    while True:
        print("\n========== CRYPTO DASHBOARD ==========")
        print("1️⃣  Start Real-Time Tracker & Graph")
        print("2️⃣  Show Historical Summary from CSV")
        print("3️⃣  Exit")
        print("=====================================")

        choice = input("Enter your choice (1-3): ")

        if choice == "1":
            live_plot()
        elif choice == "2":
            show_historical_summary()
        elif choice == "3":
            print("👋 Exiting... Goodbye!")
            break
        else:
            print("❌ Invalid choice! Try again.")

# -----------------------------------------
# 🏁 RUN PROGRAM
# -----------------------------------------
if __name__ == "__main__":
    main_menu()  