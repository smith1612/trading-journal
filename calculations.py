def calculate_trade(trade_data):
    """
    Calculates brokerage, other charges, and net P/L for a given trade.

    NOTE: This is a simplified calculation. Real-world charges (STT, Transaction Charges,
    GST, Stamp Duty, etc.) are complex and vary by exchange, segment, and broker.
    This function serves as a placeholder for a more detailed implementation.

    Args:
        trade_data (dict): A dictionary containing trade details like
                           'trade_type', 'buy_price', 'sell_price', 'quantity'.

    Returns:
        dict: A dictionary with calculated 'brokerage', 'other_charges', and 'net_pl'.
    """
    buy_value = trade_data['buy_price'] * trade_data['quantity']
    sell_value = trade_data['sell_price'] * trade_data['quantity']
    turnover = buy_value + sell_value
    gross_pl = sell_value - buy_value

    # --- Simplified Brokerage Calculation ---
    # Example: 0.05% of turnover, capped at ₹20 for intraday/F&O
    brokerage_rate = 0.0005
    brokerage = turnover * brokerage_rate

    trade_type = trade_data.get('trade_type', 'Equity')
    if trade_type in ["Intraday", "Options", "Futures"]:
        # Flat brokerage is common for discount brokers
        brokerage = min(brokerage, 20) * 2  # For buy and sell side

    # --- Simplified Other Charges ---
    # Example: A flat percentage of turnover for all other charges combined
    other_charges_rate = 0.0003
    other_charges = turnover * other_charges_rate

    # --- Net P/L ---
    total_charges = brokerage + other_charges
    net_pl = gross_pl - total_charges

    return {
        'brokerage': brokerage,
        'other_charges': other_charges,
        'net_pl': net_pl
    }
