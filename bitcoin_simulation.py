import pandas as pd
import numpy as np

def simulate_btc_price(days=60, start_price=60000, daily_volatility=0.04):
    """
    Simulates daily Bitcoin prices using Geometric Brownian Motion.
    daily_volatility of 0.04 (4%) is somewhat realistic for BTC.
    """
    np.random.seed(1)  # For reproducibility
    # drift = 0 for a neutral simulation, or slightly positive for bullish
    drift = 0.001

    # Returns are normally distributed
    daily_returns = np.random.normal(drift, daily_volatility, days)

    # Prices follow exponential of the cumulative sum of returns
    price_series = start_price * np.exp(np.cumsum(daily_returns))
    return price_series

def main():
    days = 60
    initial_cash = 10000.0

    # 1. Simulate Price Data
    prices = simulate_btc_price(days)
    dates = pd.date_range(start='2024-01-01', periods=days)
    df = pd.DataFrame({'Date': dates, 'Price': prices})

    # 2. Calculate 7-day and 30-day Moving Averages
    df['MA7'] = df['Price'].rolling(window=7).mean()
    df['MA30'] = df['Price'].rolling(window=30).mean()

    # 3. Implement 'Golden Cross' Trading Algorithm
    # Buy when MA7 crosses above MA30
    # Sell when MA7 crosses below MA30

    balance = initial_cash
    btc_holdings = 0.0
    in_position = False

    print("Bitcoin Trading Simulation - 60 Days")
    print(f"Initial Investment: ${initial_cash:,.2f}")
    print("-" * 80)
    print(f"{'Date':<12} | {'Price':<10} | {'MA7':<10} | {'MA30':<10} | {'Action':<6} | {'Portfolio Value':<15}")
    print("-" * 80)

    ledger = []

    for i in range(len(df)):
        row = df.iloc[i]
        date_str = row['Date'].strftime('%Y-%m-%d')
        price = row['Price']
        ma7 = row['MA7']
        ma30 = row['MA30']

        action = ""

        # Check if we have enough data for both MAs
        if i > 0 and not np.isnan(ma7) and not np.isnan(ma30):
            prev_ma7 = df.iloc[i-1]['MA7']
            prev_ma30 = df.iloc[i-1]['MA30']

            # Check for Golden Cross (MA7 crosses above MA30)
            if prev_ma7 <= prev_ma30 and ma7 > ma30:
                if not in_position:
                    # Buy
                    btc_holdings = balance / price
                    balance = 0
                    in_position = True
                    action = "BUY"
                    ledger.append(f"{date_str}: Bought {btc_holdings:.4f} BTC at ${price:,.2f}")

            # Check for Death Cross (MA7 crosses below MA30)
            elif prev_ma7 >= prev_ma30 and ma7 < ma30:
                if in_position:
                    # Sell
                    balance = btc_holdings * price
                    btc_holdings = 0
                    in_position = False
                    action = "SELL"
                    ledger.append(f"{date_str}: Sold BTC at ${price:,.2f} for ${balance:,.2f}")

        current_val = balance + (btc_holdings * price)
        ma7_str = f"{ma7:10.2f}" if not np.isnan(ma7) else "N/A"
        ma30_str = f"{ma30:10.2f}" if not np.isnan(ma30) else "N/A"

        print(f"{date_str:<12} | {price:10.2f} | {ma7_str:<10} | {ma30_str:<10} | {action:<6} | ${current_val:14.2f}")

    print("-" * 80)
    print("\nTrade Ledger:")
    for entry in ledger:
        print(f"  - {entry}")
    if not ledger:
        print("  - No trades executed during this period.")

    final_price = df.iloc[-1]['Price']
    final_value = balance + (btc_holdings * final_price)
    total_return = ((final_value - initial_cash) / initial_cash) * 100

    print("\nFinal Performance:")
    print(f"  End Price:         ${final_price:,.2f}")
    print(f"  Final Portfolio:   ${final_value:,.2f}")
    print(f"  Total Return:      {total_return:.2f}%")

if __name__ == "__main__":
    main()
