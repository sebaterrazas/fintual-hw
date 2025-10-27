import pytest
from pydantic import ValidationError

from fintual import Portfolio, Stock


class TestPortfolioCreation:
    """Tests for Portfolio initialization."""

    def test_create_empty_portfolio(self):
        """Test creating an empty portfolio."""
        portfolio = Portfolio()
        assert len(portfolio.stocks) == 0
        assert len(portfolio.target_allocation) == 0
        assert portfolio.get_total_value() == 0


class TestPortfolioAddStock:
    """Tests for adding stocks to portfolio."""

    def test_add_single_stock(self):
        """Test adding a single stock."""
        portfolio = Portfolio()
        stock = Stock("AAPL", quantity=100)
        stock.set_current_price(150.00)

        portfolio.add_stock(stock)
        assert len(portfolio.stocks) == 1
        assert "AAPL" in portfolio.stocks

    def test_add_multiple_stocks(self):
        """Test adding multiple different stocks."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)

        meta = Stock("META", quantity=50)
        meta.set_current_price(300.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        assert len(portfolio.stocks) == 2
        assert "AAPL" in portfolio.stocks
        assert "META" in portfolio.stocks

    def test_add_same_stock_twice_accumulates(self):
        """Test adding the same stock twice accumulates quantity."""
        portfolio = Portfolio()

        stock1 = Stock("AAPL", quantity=100)
        stock1.set_current_price(150.00)

        stock2 = Stock("AAPL", quantity=50)
        stock2.set_current_price(150.00)

        portfolio.add_stock(stock1)
        portfolio.add_stock(stock2)

        assert len(portfolio.stocks) == 1
        assert portfolio.stocks["AAPL"].quantity == 150


class TestPortfolioTargetAllocation:
    """Tests for setting target allocation."""

    def test_set_valid_allocation(self):
        """Test setting valid target allocation."""
        portfolio = Portfolio()
        portfolio.set_target_allocation({"AAPL": 0.6, "META": 0.4})

        assert portfolio.target_allocation["AAPL"] == 0.6
        assert portfolio.target_allocation["META"] == 0.4

    def test_allocation_not_summing_to_one_raises_error(self):
        """Test that allocations not summing to 100% raise error."""
        portfolio = Portfolio()
        with pytest.raises(ValidationError, match="must sum to 1.0"):
            portfolio.set_target_allocation(
                {
                    "AAPL": 0.5,
                    "META": 0.3,  # Only 80%
                }
            )

    def test_allocation_over_one_raises_error(self):
        """Test that allocations over 100% raise error."""
        portfolio = Portfolio()
        with pytest.raises(ValidationError, match="must sum to 1.0"):
            portfolio.set_target_allocation(
                {
                    "AAPL": 0.6,
                    "META": 0.6,  # 120%
                }
            )

    def test_negative_allocation_raises_error(self):
        """Test that negative allocations raise error."""
        portfolio = Portfolio()
        with pytest.raises(ValidationError):
            portfolio.set_target_allocation({"AAPL": -0.2, "META": 1.2})

    def test_allocation_over_100_percent_raises_error(self):
        """Test that individual allocation over 100% raises error."""
        portfolio = Portfolio()
        with pytest.raises(ValidationError):
            portfolio.set_target_allocation({"AAPL": 1.5})


class TestPortfolioValue:
    """Tests for portfolio value calculations."""

    def test_empty_portfolio_value(self):
        """Test value of empty portfolio."""
        portfolio = Portfolio()
        assert portfolio.get_total_value() == 0

    def test_single_stock_value(self):
        """Test portfolio value with single stock."""
        portfolio = Portfolio()
        stock = Stock("AAPL", quantity=100)
        stock.set_current_price(150.00)
        portfolio.add_stock(stock)

        assert portfolio.get_total_value() == 15000.00

    def test_multiple_stocks_value(self):
        """Test portfolio value with multiple stocks."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)

        meta = Stock("META", quantity=50)
        meta.set_current_price(300.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        # 100 * 150 + 50 * 300 = 15000 + 15000 = 30000
        assert portfolio.get_total_value() == 30000.00


class TestPortfolioCurrentAllocation:
    """Tests for current allocation calculations."""

    def test_empty_portfolio_allocation(self):
        """Test allocation of empty portfolio."""
        portfolio = Portfolio()
        alloc = portfolio.get_current_allocation()
        assert len(alloc) == 0

    def test_current_allocation_calculation(self):
        """Test current allocation percentages."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(180.00)  # Value: 18,000

        meta = Stock("META", quantity=50)
        meta.set_current_price(350.00)  # Value: 17,500

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        # Total: 35,500
        # AAPL: 18,000 / 35,500 ≈ 0.507
        # META: 17,500 / 35,500 ≈ 0.493

        alloc = portfolio.get_current_allocation()
        assert abs(alloc["AAPL"] - 0.507) < 0.001
        assert abs(alloc["META"] - 0.493) < 0.001

    def test_allocation_sums_to_one(self):
        """Test that allocations sum to 1.0."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)

        meta = Stock("META", quantity=50)
        meta.set_current_price(300.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        alloc = portfolio.get_current_allocation()
        total = sum(alloc.values())
        assert abs(total - 1.0) < 0.0001


class TestPortfolioRebalance:
    """Tests for portfolio rebalancing."""

    def test_rebalance_without_target_raises_error(self):
        """Test that rebalancing without target allocation raises error."""
        portfolio = Portfolio()
        stock = Stock("AAPL", quantity=100)
        stock.set_current_price(150.00)
        portfolio.add_stock(stock)

        with pytest.raises(ValueError, match="Target allocation not set"):
            _ = portfolio.rebalance()

    def test_rebalance_empty_portfolio_raises_error(self):
        """Test that rebalancing empty portfolio raises error."""
        portfolio = Portfolio()
        portfolio.set_target_allocation({"AAPL": 1.0})

        with pytest.raises(ValueError, match="zero value"):
            _ = portfolio.rebalance()

    def test_rebalance_stock_not_in_portfolio_raises_error(self):
        """Test rebalancing with stock in target but not in portfolio."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)
        portfolio.add_stock(aapl)

        portfolio.set_target_allocation(
            {
                "AAPL": 0.5,
                "META": 0.5,  # Not in portfolio
            }
        )

        with pytest.raises(ValueError, match="not in portfolio"):
            _ = portfolio.rebalance()

    def test_rebalance_buy_recommendation(self):
        """Test rebalancing generates buy recommendation."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(180.00)  # Value: 18,000

        meta = Stock("META", quantity=50)
        meta.set_current_price(350.00)  # Value: 17,500

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        # Total: 35,500
        # Target: 60% AAPL (21,300), 40% META (14,200)
        # Current: ~51% AAPL, ~49% META
        # Should buy AAPL, sell META

        portfolio.set_target_allocation({"AAPL": 0.6, "META": 0.4})

        plan = portfolio.rebalance()

        assert "AAPL" in plan.buy
        assert "META" in plan.sell
        assert plan.buy["AAPL"] > 0
        assert plan.sell["META"] > 0

    def test_rebalance_no_action_when_balanced(self):
        """Test no rebalancing when already balanced."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)  # Value: 15,000

        meta = Stock("META", quantity=50)
        meta.set_current_price(300.00)  # Value: 15,000

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        # Already 50/50
        portfolio.set_target_allocation({"AAPL": 0.5, "META": 0.5})

        plan = portfolio.rebalance()

        # Should have no actions (within threshold)
        assert len(plan.buy) == 0
        assert len(plan.sell) == 0


class TestPortfolioRebalanceEdgeCases:
    """Tests for edge cases in portfolio rebalancing."""

    def test_rebalance_with_zero_current_price_raises_error(self):
        """Test that rebalancing with zero current price raises error."""
        portfolio = Portfolio()

        # Add two stocks, one with zero price and one with actual price
        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(0)  # Zero price

        meta = Stock("META", quantity=50)
        meta.set_current_price(300.00)  # Non-zero price

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)
        portfolio.set_target_allocation({"AAPL": 0.5, "META": 0.5})

        with pytest.raises(ValueError, match="Current price for AAPL is not set"):
            _ = portfolio.rebalance()

    def test_rebalance_sells_stock_not_in_target(self):
        """Test that stocks not in target allocation are sold completely."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)

        meta = Stock("META", quantity=50)
        meta.set_current_price(300.00)

        tsla = Stock("TSLA", quantity=25)
        tsla.set_current_price(200.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)
        portfolio.add_stock(tsla)

        # Set target without TSLA - should sell all TSLA
        portfolio.set_target_allocation({"AAPL": 0.6, "META": 0.4})

        plan = portfolio.rebalance()

        # TSLA should be in sell actions
        assert "TSLA" in plan.sell
        assert plan.sell["TSLA"] == 25  # Sell all shares


class TestPortfolioExecuteRebalance:
    """Tests for executing rebalance plans."""

    def test_execute_rebalance_updates_quantities(self):
        """Test that executing rebalance updates quantities."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(180.00)

        meta = Stock("META", quantity=50)
        meta.set_current_price(350.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        portfolio.set_target_allocation({"AAPL": 0.6, "META": 0.4})

        initial_aapl_qty = portfolio.stocks["AAPL"].quantity
        initial_meta_qty = portfolio.stocks["META"].quantity

        plan = portfolio.rebalance()
        portfolio.execute_rebalance(plan)

        # Quantities should have changed
        assert portfolio.stocks["AAPL"].quantity > initial_aapl_qty
        assert portfolio.stocks["META"].quantity < initial_meta_qty

    def test_execute_rebalance_achieves_target(self):
        """Test that executing rebalance achieves target allocation."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(180.00)

        meta = Stock("META", quantity=50)
        meta.set_current_price(350.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        portfolio.set_target_allocation({"AAPL": 0.6, "META": 0.4})

        plan = portfolio.rebalance()
        portfolio.execute_rebalance(plan)

        final_alloc = portfolio.get_current_allocation()

        # Should be very close to target (within 0.01%)
        assert abs(final_alloc["AAPL"] - 0.6) < 0.0001
        assert abs(final_alloc["META"] - 0.4) < 0.0001

    def test_execute_rebalance_removes_negligible_quantities(self):
        """Test that stocks with negligible quantities are removed."""
        from fintual.models import RebalancePlan

        portfolio = Portfolio()

        # Create a stock with a small quantity
        aapl = Stock("AAPL", quantity=0.1)
        aapl.set_current_price(150.00)
        portfolio.add_stock(aapl)

        # Create a rebalance plan that sells almost all shares
        # leaving a negligible amount (less than MIN_QUANTITY_THRESHOLD)
        plan = RebalancePlan(sell={"AAPL": 0.0999999})

        portfolio.execute_rebalance(plan)

        # AAPL should be removed from portfolio due to negligible quantity
        assert "AAPL" not in portfolio.stocks

    def test_execute_rebalance_buy_nonexistent_stock_raises_error(self):
        """Test that buying a stock not in portfolio raises error."""
        from fintual.models import RebalancePlan

        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)
        portfolio.add_stock(aapl)

        # Try to buy a stock that doesn't exist in portfolio
        plan = RebalancePlan(buy={"META": 10.0})

        with pytest.raises(ValueError, match="Cannot buy META - not in portfolio"):
            portfolio.execute_rebalance(plan)


class TestPortfolioSummary:
    """Tests for portfolio summary generation."""

    def test_get_summary_contains_key_info(self):
        """Test that summary contains key portfolio information."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)
        portfolio.add_stock(aapl)

        portfolio.set_target_allocation({"AAPL": 1.0})

        summary = portfolio.get_summary()

        assert "AAPL" in summary
        assert "100" in summary
        assert "15,000" in summary or "15000" in summary
        assert "Target Allocation" in summary

    def test_repr(self):
        """Test portfolio __repr__ method."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)
        portfolio.add_stock(aapl)

        repr_str = repr(portfolio)
        assert "Portfolio" in repr_str
        assert "1" in repr_str  # Number of stocks
        assert "15,000" in repr_str or "15000" in repr_str
