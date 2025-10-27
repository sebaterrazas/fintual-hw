"""
Configuration constants for the portfolio management system.
"""

# Rebalancing thresholds
MIN_TRADE_THRESHOLD = 0.01  # Minimum shares to trade (avoid tiny trades)
MIN_QUANTITY_THRESHOLD = 0.001  # Minimum quantity before removing stock from portfolio

# Validation tolerances
ALLOCATION_SUM_TOLERANCE = 0.0001  # Tolerance for allocation percentages summing to 1.0

# Display formatting
SUMMARY_WIDTH = 70
COLUMN_WIDTHS = {
    "symbol": 10,
    "quantity": 12,
    "price": 12,
    "value": 15,
    "allocation": 10,
}
