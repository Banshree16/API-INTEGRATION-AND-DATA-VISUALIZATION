"""
Crypto Price Tracker Dashboard
Using CoinGecko API + Matplotlib + Tkinter
"""

import requests
import pandas as pd
import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure



# -----------------------------
# Fetch current price data
# -----------------------------
def fetch_current_data(coin_id):
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}"
    r = requests.get(url)

    # Check if API returned valid JSON
    if r.status_code != 200:
        raise Exception(f"API Error: Status Code {r.status_code}")

    data = r.json()

    # Handle API error message (rate limit / not found)
    if "error" in data:
        raise Exception(f"API Error: {data['error']}")

    # Check mandatory field
    if "market_data" not in data:
        raise Exception("API response missing 'market_data' (Rate limit or invalid coin). Try again.")

    market = data["market_data"]

    result = {
        "name": data.get("name", "N/A"),
        "symbol": data.get("symbol", "").upper(),
        "price": market["current_price"]["usd"],
        "high_24h": market["high_24h"]["usd"],
        "low_24h": market["low_24h"]["usd"],
        "market_cap": market["market_cap"]["usd"]
    }
    return result



# -----------------------------
# Fetch last 30-day price chart
# -----------------------------
def fetch_price_history(coin_id):
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {"vs_currency": "usd", "days": 30}

    r = requests.get(url, params=params)

    if r.status_code != 200:
        raise Exception(f"History API Error: {r.status_code}")

    data = r.json()

    if "prices" not in data:
        raise Exception("Price history missing in API response.")

    prices = data["prices"]

    df = pd.DataFrame(prices, columns=["timestamp", "price"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    return df



# -----------------------------
# GUI Dashboard Class
# -----------------------------
class CryptoDashboard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Crypto Price Tracker Dashboard")
        self.geometry("900x700")

        # Dropdown for selecting coin
        ttk.Label(self, text="Select Cryptocurrency:", font=("Arial", 12)).pack(pady=5)

        self.coins = {"Bitcoin": "bitcoin", "Ethereum": "ethereum", "Dogecoin": "dogecoin",
                      "BNB": "binancecoin", "Solana": "solana"}

        self.coin_var = tk.StringVar(value="bitcoin")
        dropdown = ttk.Combobox(self, textvariable=self.coin_var, values=list(self.coins.values()), width=20)
        dropdown.pack(pady=5)

        # Fetch button
        ttk.Button(self, text="Fetch Data", command=self.load_data).pack(pady=8)

        # Result text
        self.text_box = tk.Text(self, height=8, width=70, font=("Arial", 11))
        self.text_box.pack(pady=10)

        # Chart area
        self.chart_frame = ttk.Frame(self)
        self.chart_frame.pack(fill=tk.BOTH, expand=True)

        self.canvas = None

    # Load & display data
    def load_data(self):
        coin_id = self.coin_var.get()

        try:
            current = fetch_current_data(coin_id)
            df = fetch_price_history(coin_id)

            # Display text info
            self.text_box.delete("1.0", tk.END)
            self.text_box.insert(tk.END, f"Name: {current['name']}\n")
            self.text_box.insert(tk.END, f"Symbol: {current['symbol']}\n")
            self.text_box.insert(tk.END, f"Current Price: ${current['price']}\n")
            self.text_box.insert(tk.END, f"24h High: ${current['high_24h']}\n")
            self.text_box.insert(tk.END, f"24h Low: ${current['low_24h']}\n")
            self.text_box.insert(tk.END, f"Market Cap: ${current['market_cap']}\n")

            # Plot chart
            fig = Figure(figsize=(8, 4), dpi=100)
            ax = fig.add_subplot(111)

            ax.plot(df["timestamp"], df["price"], marker='o')
            ax.set_title(f"Last 30 Days Price — {current['name']}")
            ax.set_xlabel("Date")
            ax.set_ylabel("Price (USD)")
            ax.grid(True)

            if self.canvas:
                self.canvas.get_tk_widget().destroy()

            self.canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
            self.canvas.draw()
            self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        except Exception as e:
            messagebox.showerror("Error", str(e))


# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    app = CryptoDashboard()
    app.mainloop()
