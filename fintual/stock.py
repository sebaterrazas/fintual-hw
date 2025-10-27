from typing_extensions import override

from fintual.models import StockData


class Stock:
    """
    Represents a single stock in the portfolio.

    Attributes:
        symbol (str): The stock ticker symbol (e.g., 'AAPL', 'META')
        quantity (float): The number of shares owned
        _current_price (float): The last known price per share
    """

    def __init__(self, symbol: str, quantity: float = 0):
        """
        Initialize a Stock instance.

        Args:
            symbol (str): The stock ticker symbol
            quantity (float): The number of shares owned (default: 0)

        Raises:
            ValidationError: If symbol or quantity don't meet validation rules
        """
        # Validate using Pydantic model
        validated = StockData(symbol=symbol, quantity=quantity, current_price=0.0)

        self.symbol: str = validated.symbol
        self.quantity: float = validated.quantity
        self._current_price: float = validated.current_price

    def set_current_price(self, price: float) -> None:
        """
        Set the current price for this stock with validation.

        Args:
            price (float): The latest price per share to set

        Raises:
            ValidationError: If price is negative
        """
        # Validate using Pydantic model
        validated = StockData(symbol=self.symbol, quantity=self.quantity, current_price=price)
        self._current_price = validated.current_price

    def get_current_price(self) -> float:
        """
        Get the stored current price without updating it.

        Returns:
            float: The last stored price
        """
        return self._current_price

    def get_position_value(self) -> float:
        """
        Calculate the total value of this stock position.

        Returns:
            float: The total value (quantity * current_price)
        """
        return self.quantity * self._current_price

    def update_quantity(self, delta: float) -> None:
        """
        Update the quantity by a delta amount.

        Args:
            delta (float): Amount to add (positive) or subtract (negative)

        Raises:
            ValueError: If resulting quantity would be negative
        """
        new_quantity = self.quantity + delta
        if new_quantity < 0:
            raise ValueError(
                f"Cannot update quantity by {delta}: would result in negative quantity"
            )

        # Validate new quantity
        validated = StockData(
            symbol=self.symbol, quantity=new_quantity, current_price=self._current_price
        )
        self.quantity = validated.quantity

    @override
    def __repr__(self) -> str:
        return (
            "Stock("
            + f"symbol='{self.symbol}',"
            + f"quantity={self.quantity},"
            + f"price=${self._current_price:.2f}"
            + ")"
        )
