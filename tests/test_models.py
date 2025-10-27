import pytest
from pydantic import ValidationError

from fintual.models import AllocationData, RebalanceAction, RebalancePlan, StockData


class TestStockData:
    """Tests for StockData Pydantic model."""

    def test_create_valid_stock_data(self):
        """Test creating valid stock data."""
        stock_data = StockData(symbol="AAPL", quantity=100, current_price=150.0)
        assert stock_data.symbol == "AAPL"
        assert stock_data.quantity == 100
        assert stock_data.current_price == 150.0

    def test_symbol_uppercase_conversion(self):
        """Test that symbols are automatically uppercased."""
        stock_data = StockData(symbol="aapl", quantity=50, current_price=100.0)
        assert stock_data.symbol == "AAPL"

    def test_symbol_whitespace_stripped(self):
        """Test that symbols are stripped of whitespace."""
        stock_data = StockData(symbol="  TSLA  ", quantity=25, current_price=200.0)
        assert stock_data.symbol == "TSLA"

    def test_negative_quantity_raises_error(self):
        """Test that negative quantities raise validation error."""
        with pytest.raises(ValidationError, match="Value must be non-negative"):
            _ = StockData(symbol="AAPL", quantity=-10, current_price=150.0)

    def test_negative_price_raises_error(self):
        """Test that negative prices raise validation error."""
        with pytest.raises(ValidationError, match="Value must be non-negative"):
            _ = StockData(symbol="AAPL", quantity=100, current_price=-50.0)

    def test_position_value_property(self):
        """Test the position_value property calculation."""
        stock_data = StockData(symbol="AAPL", quantity=100, current_price=150.0)
        assert stock_data.position_value == 15000.0

    def test_position_value_with_zero_quantity(self):
        """Test position value with zero quantity."""
        stock_data = StockData(symbol="AAPL", quantity=0, current_price=150.0)
        assert stock_data.position_value == 0.0

    def test_position_value_with_zero_price(self):
        """Test position value with zero price."""
        stock_data = StockData(symbol="AAPL", quantity=100, current_price=0.0)
        assert stock_data.position_value == 0.0


class TestAllocationData:
    """Tests for AllocationData Pydantic model."""

    def test_create_valid_allocation(self):
        """Test creating valid allocation data."""
        allocation = AllocationData(allocations={"AAPL": 0.6, "META": 0.4})
        assert allocation.allocations["AAPL"] == 0.6
        assert allocation.allocations["META"] == 0.4

    def test_allocation_not_summing_to_one_raises_error(self):
        """Test that allocations not summing to 100% raise error."""
        with pytest.raises(ValidationError, match="must sum to 1.0"):
            _ = AllocationData(allocations={"AAPL": 0.5, "META": 0.3})

    def test_allocation_over_one_raises_error(self):
        """Test that allocations over 100% raise error."""
        with pytest.raises(ValidationError, match="must sum to 1.0"):
            _ = AllocationData(allocations={"AAPL": 0.6, "META": 0.6})

    def test_negative_allocation_raises_error(self):
        """Test that negative allocations raise error."""
        with pytest.raises(ValidationError, match="must be between 0 and 1"):
            _ = AllocationData(allocations={"AAPL": -0.2, "META": 1.2})

    def test_allocation_over_100_percent_raises_error(self):
        """Test that individual allocation over 100% raises error."""
        with pytest.raises(ValidationError, match="must be between 0 and 1"):
            _ = AllocationData(allocations={"AAPL": 1.5})


class TestRebalanceAction:
    """Tests for RebalanceAction Pydantic model."""

    def test_create_valid_rebalance_action(self):
        """Test creating valid rebalance action."""
        action = RebalanceAction(symbol="AAPL", quantity=10.5, value=1575.0)
        assert action.symbol == "AAPL"
        assert action.quantity == 10.5
        assert action.value == 1575.0

    def test_symbol_uppercase_conversion(self):
        """Test that symbols are automatically uppercased."""
        action = RebalanceAction(symbol="aapl", quantity=10, value=1500.0)
        assert action.symbol == "AAPL"

    def test_symbol_whitespace_stripped(self):
        """Test that symbols are stripped of whitespace."""
        action = RebalanceAction(symbol="  META  ", quantity=5, value=1750.0)
        assert action.symbol == "META"

    def test_zero_quantity_raises_error(self):
        """Test that zero quantity raises validation error."""
        with pytest.raises(ValidationError):
            _ = RebalanceAction(symbol="AAPL", quantity=0, value=1500.0)

    def test_negative_quantity_raises_error(self):
        """Test that negative quantity raises validation error."""
        with pytest.raises(ValidationError):
            _ = RebalanceAction(symbol="AAPL", quantity=-10, value=1500.0)

    def test_zero_value_raises_error(self):
        """Test that zero value raises validation error."""
        with pytest.raises(ValidationError):
            _ = RebalanceAction(symbol="AAPL", quantity=10, value=0)

    def test_negative_value_raises_error(self):
        """Test that negative value raises validation error."""
        with pytest.raises(ValidationError):
            _ = RebalanceAction(symbol="AAPL", quantity=10, value=-1500.0)


class TestRebalancePlan:
    """Tests for RebalancePlan Pydantic model."""

    def test_create_empty_plan(self):
        """Test creating empty rebalance plan."""
        plan = RebalancePlan()
        assert len(plan.buy) == 0
        assert len(plan.sell) == 0
        assert not plan.has_actions

    def test_create_plan_with_buy_actions(self):
        """Test creating plan with buy actions."""
        plan = RebalancePlan(buy={"AAPL": 10.5, "META": 5.2})
        assert plan.buy["AAPL"] == 10.5
        assert plan.buy["META"] == 5.2
        assert plan.has_actions

    def test_create_plan_with_sell_actions(self):
        """Test creating plan with sell actions."""
        plan = RebalancePlan(sell={"AAPL": 20.0, "TSLA": 15.5})
        assert plan.sell["AAPL"] == 20.0
        assert plan.sell["TSLA"] == 15.5
        assert plan.has_actions

    def test_create_plan_with_buy_and_sell(self):
        """Test creating plan with both buy and sell actions."""
        plan = RebalancePlan(buy={"AAPL": 10.0}, sell={"META": 5.0})
        assert plan.buy["AAPL"] == 10.0
        assert plan.sell["META"] == 5.0
        assert plan.has_actions

    def test_negative_buy_quantity_raises_error(self):
        """Test that negative buy quantity raises validation error."""
        with pytest.raises(ValidationError, match="must be positive"):
            _ = RebalancePlan(buy={"AAPL": -10.0})

    def test_zero_buy_quantity_raises_error(self):
        """Test that zero buy quantity raises validation error."""
        with pytest.raises(ValidationError, match="must be positive"):
            _ = RebalancePlan(buy={"AAPL": 0.0})

    def test_negative_sell_quantity_raises_error(self):
        """Test that negative sell quantity raises validation error."""
        with pytest.raises(ValidationError, match="must be positive"):
            _ = RebalancePlan(sell={"META": -5.0})

    def test_zero_sell_quantity_raises_error(self):
        """Test that zero sell quantity raises validation error."""
        with pytest.raises(ValidationError, match="must be positive"):
            _ = RebalancePlan(sell={"META": 0.0})

    def test_has_actions_property_false(self):
        """Test has_actions property returns False for empty plan."""
        plan = RebalancePlan()
        assert not plan.has_actions

    def test_has_actions_property_true_with_buy(self):
        """Test has_actions property returns True with buy actions."""
        plan = RebalancePlan(buy={"AAPL": 10.0})
        assert plan.has_actions

    def test_has_actions_property_true_with_sell(self):
        """Test has_actions property returns True with sell actions."""
        plan = RebalancePlan(sell={"META": 5.0})
        assert plan.has_actions

    def test_get_actions_summary_empty(self):
        """Test get_actions_summary for empty plan."""
        plan = RebalancePlan()
        summary = plan.get_actions_summary()
        assert summary == "No rebalancing needed"

    def test_get_actions_summary_buy_only(self):
        """Test get_actions_summary with only buy actions."""
        plan = RebalancePlan(buy={"AAPL": 10.5, "META": 5.25})
        summary = plan.get_actions_summary()
        assert "BUY:" in summary
        assert "AAPL: 10.50 shares" in summary
        assert "META: 5.25 shares" in summary
        assert "SELL:" not in summary

    def test_get_actions_summary_sell_only(self):
        """Test get_actions_summary with only sell actions."""
        plan = RebalancePlan(sell={"TSLA": 20.0, "NVDA": 15.5})
        summary = plan.get_actions_summary()
        assert "SELL:" in summary
        assert "TSLA: 20.00 shares" in summary
        assert "NVDA: 15.50 shares" in summary
        assert "BUY:" not in summary

    def test_get_actions_summary_buy_and_sell(self):
        """Test get_actions_summary with both buy and sell actions."""
        plan = RebalancePlan(buy={"AAPL": 10.0}, sell={"META": 5.0})
        summary = plan.get_actions_summary()
        assert "BUY:" in summary
        assert "AAPL: 10.00 shares" in summary
        assert "SELL:" in summary
        assert "META: 5.00 shares" in summary
