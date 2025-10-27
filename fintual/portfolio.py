from typing_extensions import override

from fintual.config import (
    COLUMN_WIDTHS,
    MIN_QUANTITY_THRESHOLD,
    MIN_TRADE_THRESHOLD,
    SUMMARY_WIDTH,
)
from fintual.models import AllocationData, RebalancePlan
from fintual.stock import Stock


class Portfolio:
    """
    Represents a portfolio of stocks with target allocation percentages.

    The portfolio maintains both:
    1. Current holdings (stocks with quantities)
    2. Target allocation (desired percentage distribution)

    Uses Pydantic models for data validation and business rule enforcement.

    Attributes:
        stocks (dict[str, Stock]): Dictionary mapping stock symbols to Stock objects
        target_allocation (dict[str, float]): Target allocation percentages
    """

    def __init__(self):
        """Initialize an empty portfolio."""
        self.stocks: dict[str, Stock] = {}
        self.target_allocation: dict[str, float] = {}

    def add_stock(self, stock: Stock) -> None:
        """
        Add a stock to the portfolio or update existing stock quantity.

        Args:
            stock (Stock): The Stock object to add
        """
        if stock.symbol in self.stocks:
            # If stock already exists, add to the quantity
            self.stocks[stock.symbol].quantity += stock.quantity
        else:
            self.stocks[stock.symbol] = stock

    def set_target_allocation(self, allocation: dict[str, float]) -> None:
        """
        Set the target allocation percentages for the portfolio.

        The percentages should sum to 1.0 (100%). This method validates
        using Pydantic models.

        Args:
            allocation (dict[str, float]): Mapping stock symbols to their target percentages
                       (e.g., {'AAPL': 0.6, 'META': 0.4} for 60% AAPL, 40% META)

        Raises:
            ValidationError: If allocations don't meet validation rules
        """
        # Validate using Pydantic model
        validated = AllocationData(allocations=allocation)
        self.target_allocation = validated.allocations

    def get_total_value(self) -> float:
        """
        Calculate the total value of the portfolio.

        Returns:
            float: Sum of all stock positions' values
        """
        return sum(stock.get_position_value() for stock in self.stocks.values())

    def get_current_allocation(self) -> dict[str, float]:
        """
        Calculate the current allocation percentages of the portfolio.

        Returns:
            dict[str, float]: Mapping symbols to their current allocation percentages
        """
        total_value = self.get_total_value()
        if total_value == 0:
            return dict.fromkeys(self.stocks.keys(), 0.0)

        return {
            symbol: stock.get_position_value() / total_value
            for symbol, stock in self.stocks.items()
        }

    def rebalance(self) -> RebalancePlan:
        """
        Calculate which stocks should be bought or sold to match target allocation.

        This method performs the following steps:
        1. Calculate the total portfolio value
        2. For each stock in target allocation:
           - Calculate target value (total_value * target_percentage)
           - Calculate current value
           - Determine difference (target - current)
           - Convert difference to number of shares to buy/sell

        Returns:
            RebalancePlan: Pydantic model with buy/sell recommendations

        Raises:
            ValueError: If target allocation not set or portfolio has zero value
        """
        if not self.target_allocation:
            raise ValueError("Target allocation not set. Use set_target_allocation() first.")

        total_value = self.get_total_value()

        if total_value == 0:
            raise ValueError("Portfolio has zero value. Cannot rebalance empty portfolio.")

        buy_actions: dict[str, float] = {}
        sell_actions: dict[str, float] = {}

        # Check all stocks in target allocation
        for symbol, target_pct in self.target_allocation.items():
            # Calculate target value for this stock
            target_value = total_value * target_pct

            # Get current value (0 if stock not owned)
            if symbol not in self.stocks:
                raise ValueError(
                    f"Stock {symbol} is in target allocation but not in portfolio. "
                    + "Add it with set_current_price() first."
                )

            stock = self.stocks[symbol]
            current_value = stock.get_position_value()
            current_price = stock.get_current_price()

            if current_price == 0:
                raise ValueError(
                    f"Current price for {symbol} is not set. " + "Call set_current_price() first."
                )

            # Calculate difference in value
            value_difference = target_value - current_value

            # Convert value difference to shares
            shares_difference = value_difference / current_price

            # Categorize as buy or sell (with threshold from config)
            if shares_difference > MIN_TRADE_THRESHOLD:
                buy_actions[symbol] = shares_difference
            elif shares_difference < -MIN_TRADE_THRESHOLD:
                sell_actions[symbol] = abs(shares_difference)

        # Check for stocks owned but not in target allocation (should be sold completely)
        for symbol, stock in self.stocks.items():
            if symbol not in self.target_allocation and stock.quantity > 0:
                sell_actions[symbol] = stock.quantity

        # Return validated Pydantic model
        return RebalancePlan(buy=buy_actions, sell=sell_actions)

    def execute_rebalance(self, rebalance_plan: RebalancePlan) -> None:
        """
        Execute a rebalance plan by updating stock quantities.

        This is a helper method to actually apply the rebalance recommendations.
        In a real system, this would interface with a broker API.

        Args:
            rebalance_plan (RebalancePlan): The RebalancePlan returned by rebalance()
        """
        # Execute sells first
        for symbol, quantity in rebalance_plan.sell.items():
            if symbol in self.stocks:
                self.stocks[symbol].quantity -= quantity
                # Remove stock if quantity becomes negligible (threshold from config)
                if self.stocks[symbol].quantity < MIN_QUANTITY_THRESHOLD:
                    del self.stocks[symbol]

        # Execute buys
        for symbol, quantity in rebalance_plan.buy.items():
            if symbol in self.stocks:
                self.stocks[symbol].quantity += quantity
            else:
                # This shouldn't happen if rebalance() is used correctly
                raise ValueError(f"Cannot buy {symbol} - not in portfolio")

    def get_summary(self) -> str:
        """
        Generate a human-readable summary of the portfolio.

        Uses configuration constants for formatting.

        Returns:
            str: Formatted string with portfolio details
        """
        total_value = self.get_total_value()
        current_alloc = self.get_current_allocation()

        # Use column widths from config
        col = COLUMN_WIDTHS

        lines = [
            "=" * SUMMARY_WIDTH,
            "PORTFOLIO SUMMARY",
            "=" * SUMMARY_WIDTH,
            f"Total Value: ${total_value:,.2f}",
            "",
            "Current Holdings:",
            "-" * SUMMARY_WIDTH,
            (
                f"{'Symbol':<{col['symbol']}} "
                f"{'Quantity':<{col['quantity']}} "
                f"{'Price':<{col['price']}} "
                f"{'Value':<{col['value']}} "
                f"{'Allocation':<{col['allocation']}}"
            ),
            "-" * SUMMARY_WIDTH,
        ]

        for symbol, stock in sorted(self.stocks.items()):
            value = stock.get_position_value()
            alloc = current_alloc.get(symbol, 0) * 100

            # Format each field separately for clarity
            symbol_str = f"{symbol:<{col['symbol']}}"
            quantity_str = f"{stock.quantity:<{col['quantity']}.2f}"
            price_str = f"${stock.get_current_price():<{col['price'] - 1}.2f}"
            value_str = f"${value:<{col['value'] - 1},.2f}"
            alloc_str = f"{alloc:<{col['allocation'] - 1}.1f}%"

            lines.append(f"{symbol_str} {quantity_str} {price_str} {value_str} {alloc_str}")

        if self.target_allocation:
            lines.extend(
                [
                    "",
                    "Target Allocation:",
                    "-" * SUMMARY_WIDTH,
                ]
            )
            for symbol, target_pct in sorted(self.target_allocation.items()):
                lines.append(f"{symbol:<{col['symbol']}} {target_pct * 100:>6.1f}%")

        lines.append("=" * SUMMARY_WIDTH)

        return "\n".join(lines)

    @override
    def __repr__(self) -> str:
        return (
            "Portfolio("
            + f"stocks={len(self.stocks)},"
            + f"total_value=${self.get_total_value():.2f}"
            + ")"
        )
