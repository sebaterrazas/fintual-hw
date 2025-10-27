from pydantic import BaseModel, Field, field_validator, model_validator


class StockData(BaseModel):
    """
    Validated stock data model.

    Ensures stock symbols and quantities meet business rules.
    """

    symbol: str = Field(..., min_length=1, max_length=10, description="Stock ticker symbol")
    quantity: float = Field(default=0, description="Number of shares owned")
    current_price: float = Field(default=0, description="Current price per share")

    @field_validator("symbol")
    @classmethod
    def symbol_uppercase(cls, v: str) -> str:
        """Ensure stock symbols are uppercase.

        Args:
            v (str): The symbol to validate

        Returns:
            str: The validated symbol
        """
        return v.upper().strip()

    @field_validator("quantity", "current_price")
    @classmethod
    def validate_positive(cls, v: float) -> float:
        """Ensure quantity and price are non-negative.


        Args:
            v (float): The value to validate

        Returns:
            float: The validated value
        """
        if v < 0:
            raise ValueError("Value must be non-negative")
        return v

    @property
    def position_value(self) -> float:
        """Calculate total position value.

        Returns:
            float: The total value of the stock position
        """
        return self.quantity * self.current_price


class AllocationData(BaseModel):
    """
    Validated allocation data model.

    Ensures target allocations sum to 100% and are valid percentages.
    """

    allocations: dict[str, float] = Field(..., description="Target allocations by symbol")

    @field_validator("allocations")
    @classmethod
    def validate_percentages(cls, v: dict[str, float]) -> dict[str, float]:
        """Validate that all percentages are between 0 and 1."""
        for symbol, pct in v.items():
            if not 0 <= pct <= 1:
                raise ValueError(f"Allocation for {symbol} must be between 0 and 1, got {pct}")
        return v

    @model_validator(mode="after")
    def validate_sum(self) -> "AllocationData":
        """Validate that allocations sum to approximately 1.0 (100%)."""
        from fintual.config import ALLOCATION_SUM_TOLERANCE

        total = sum(self.allocations.values())
        if abs(total - 1.0) > ALLOCATION_SUM_TOLERANCE:
            raise ValueError(f"Allocations must sum to 1.0 (100%), got {total:.4f}")
        return self


class RebalanceAction(BaseModel):
    """
    Individual rebalance action for a single stock.
    """

    symbol: str = Field(..., description="Stock ticker symbol")
    quantity: float = Field(gt=0, description="Number of shares to trade")
    value: float = Field(gt=0, description="Dollar value of the trade")

    @field_validator("symbol")
    @classmethod
    def symbol_uppercase(cls, v: str) -> str:
        """Ensure stock symbols are uppercase.

        Args:
            v (str): The symbol to validate

        Returns:
            str: The validated symbol
        """
        return v.upper().strip()


class RebalancePlan(BaseModel):
    """
    Complete rebalancing plan with buy and sell actions.
    """

    buy: dict[str, float] = Field(default_factory=dict, description="Stocks to buy with quantities")
    sell: dict[str, float] = Field(
        default_factory=dict, description="Stocks to sell with quantities"
    )

    @field_validator("buy", "sell")
    @classmethod
    def validate_quantities(cls, v: dict[str, float]) -> dict[str, float]:
        """Ensure all quantities are positive.

        Args:
            v (dict[str, float]): The quantities to validate

        Returns:
            dict[str, float]: The validated quantities
        """
        for symbol, qty in v.items():
            if qty <= 0:
                raise ValueError(f"Quantity for {symbol} must be positive, got {qty}")
        return v

    @property
    def has_actions(self) -> bool:
        """Check if the plan has any actions.

        Returns:
            bool: True if the plan has any actions, False otherwise
        """
        return bool(self.buy or self.sell)

    def get_actions_summary(self) -> str:
        """Get a human-readable summary of the rebalance plan.

        Returns:
            str: The summary of the rebalance plan
        """
        lines: list[str] = []

        if self.buy:
            lines.append("BUY:")
            for symbol, qty in self.buy.items():
                lines.append(f"  {symbol}: {qty:.2f} shares")

        if self.sell:
            lines.append("SELL:")
            for symbol, qty in self.sell.items():
                lines.append(f"  {symbol}: {qty:.2f} shares")

        return "\n".join(lines) if lines else "No rebalancing needed"
