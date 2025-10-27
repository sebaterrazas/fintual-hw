import pytest
from pydantic import ValidationError

from fintual import Stock


class TestStockCreation:
    """Tests for Stock initialization."""

    def test_create_stock_basic(self):
        """Test creating a basic stock."""
        stock = Stock("AAPL", quantity=100)
        assert stock.symbol == "AAPL"
        assert stock.quantity == 100
        assert stock.get_current_price() == 0.0

    def test_create_stock_default_quantity(self):
        """Test creating stock with default quantity."""
        stock = Stock("META")
        assert stock.symbol == "META"
        assert stock.quantity == 0

    def test_symbol_uppercase_conversion(self):
        """Test that symbols are automatically uppercased."""
        stock = Stock("aapl", quantity=50)
        assert stock.symbol == "AAPL"

    def test_symbol_whitespace_stripped(self):
        """Test that symbols are stripped of whitespace."""
        stock = Stock("  TSLA  ", quantity=25)
        assert stock.symbol == "TSLA"

    def test_negative_quantity_raises_error(self):
        """Test that negative quantities raise validation error."""
        with pytest.raises(ValidationError):
            _ = Stock("AAPL", quantity=-10)


class TestStockPrice:
    """Tests for stock price operations."""

    def test_set_current_price(self):
        """Test setting the current price."""
        stock = Stock("AAPL", quantity=100)
        stock.set_current_price(150.00)
        assert stock.get_current_price() == 150.00

    def test_set_price_zero(self):
        """Test setting price to zero is allowed."""
        stock = Stock("AAPL")
        stock.set_current_price(0)
        assert stock.get_current_price() == 0.0

    def test_negative_price_raises_error(self):
        """Test that negative prices raise validation error."""
        stock = Stock("AAPL", quantity=100)
        with pytest.raises(ValidationError):
            stock.set_current_price(-50.00)


class TestStockPositionValue:
    """Tests for position value calculations."""

    def test_position_value_calculation(self):
        """Test calculating position value."""
        stock = Stock("AAPL", quantity=100)
        stock.set_current_price(150.00)
        assert stock.get_position_value() == 15000.00

    def test_position_value_zero_quantity(self):
        """Test position value with zero quantity."""
        stock = Stock("AAPL", quantity=0)
        stock.set_current_price(150.00)
        assert stock.get_position_value() == 0.0

    def test_position_value_zero_price(self):
        """Test position value with zero price."""
        stock = Stock("AAPL", quantity=100)
        stock.set_current_price(0)
        assert stock.get_position_value() == 0.0

    def test_position_value_fractional_shares(self):
        """Test position value with fractional shares."""
        stock = Stock("AAPL", quantity=12.5)
        stock.set_current_price(200.00)
        assert stock.get_position_value() == 2500.00


class TestStockUpdateQuantity:
    """Tests for updating stock quantities."""

    def test_increase_quantity(self):
        """Test increasing quantity."""
        stock = Stock("AAPL", quantity=100)
        stock.update_quantity(50)
        assert stock.quantity == 150

    def test_decrease_quantity(self):
        """Test decreasing quantity."""
        stock = Stock("AAPL", quantity=100)
        stock.update_quantity(-30)
        assert stock.quantity == 70

    def test_decrease_to_zero(self):
        """Test decreasing quantity to zero."""
        stock = Stock("AAPL", quantity=100)
        stock.update_quantity(-100)
        assert stock.quantity == 0

    def test_negative_result_raises_error(self):
        """Test that updates resulting in negative quantity raise error."""
        stock = Stock("AAPL", quantity=100)
        with pytest.raises(ValueError, match="would result in negative quantity"):
            stock.update_quantity(-150)


class TestStockRepresentation:
    """Tests for stock string representation."""

    def test_repr(self):
        """Test stock __repr__ method."""
        stock = Stock("AAPL", quantity=100)
        stock.set_current_price(150.00)
        repr_str = repr(stock)
        assert "AAPL" in repr_str
        assert "100" in repr_str
        assert "150.00" in repr_str
