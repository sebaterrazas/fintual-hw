import pytest
from pydantic import ValidationError

from fintual import Portfolio, Stock


class TestBasicRebalancingWorkflow:
    """Test complete rebalancing workflow with two stocks."""

    def test_two_stock_portfolio_rebalancing(self):
        """Test basic two-stock portfolio rebalancing scenario."""
        # Create portfolio
        portfolio = Portfolio()

        # Create stocks with initial holdings
        meta = Stock("META", quantity=50)
        meta.set_current_price(350.00)  # Value: $17,500

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(180.00)  # Value: $18,000

        # Add to portfolio
        portfolio.add_stock(meta)
        portfolio.add_stock(aapl)

        # Verify initial state
        assert portfolio.get_total_value() == 35_500.00

        initial_alloc = portfolio.get_current_allocation()
        assert abs(initial_alloc["META"] - 0.493) < 0.001
        assert abs(initial_alloc["AAPL"] - 0.507) < 0.001

        # Set target allocation: 40% META, 60% AAPL
        portfolio.set_target_allocation({"META": 0.40, "AAPL": 0.60})

        # Get rebalance plan
        plan = portfolio.rebalance()

        # Should buy AAPL, sell META
        assert "AAPL" in plan.buy
        assert "META" in plan.sell
        assert plan.has_actions

        # Execute rebalance
        portfolio.execute_rebalance(plan)

        # Verify final allocation matches target
        final_alloc = portfolio.get_current_allocation()
        assert abs(final_alloc["META"] - 0.40) < 0.0001
        assert abs(final_alloc["AAPL"] - 0.60) < 0.0001

        # Total value should remain the same
        assert abs(portfolio.get_total_value() - 35_500.00) < 0.01


class TestThreeStockPortfolio:
    """Test rebalancing with three stocks."""

    def test_three_stock_rebalancing(self):
        """Test three-stock portfolio rebalancing."""
        portfolio = Portfolio()

        # Create stocks
        googl = Stock("GOOGL", quantity=80)
        googl.set_current_price(140.00)  # Value: $11,200

        tsla = Stock("TSLA", quantity=40)
        tsla.set_current_price(250.00)  # Value: $10,000

        msft = Stock("MSFT", quantity=30)
        msft.set_current_price(380.00)  # Value: $11,400

        # Add to portfolio
        portfolio.add_stock(googl)
        portfolio.add_stock(tsla)
        portfolio.add_stock(msft)

        # Total: $32,600
        assert portfolio.get_total_value() == 32_600.00

        # Set target: 30% GOOGL, 30% TSLA, 40% MSFT
        portfolio.set_target_allocation({"GOOGL": 0.30, "TSLA": 0.30, "MSFT": 0.40})

        # Get rebalance plan
        plan = portfolio.rebalance()

        # Execute rebalance
        portfolio.execute_rebalance(plan)

        # Verify final allocation
        final_alloc = portfolio.get_current_allocation()
        assert abs(final_alloc["GOOGL"] - 0.30) < 0.0001
        assert abs(final_alloc["TSLA"] - 0.30) < 0.0001
        assert abs(final_alloc["MSFT"] - 0.40) < 0.0001


class TestValidationScenarios:
    """Test various validation scenarios."""

    def test_symbol_normalization(self):
        """Test that symbols are normalized (uppercase, stripped)."""
        stock = Stock("  aapl  ", quantity=100)
        assert stock.symbol == "AAPL"

        portfolio = Portfolio()
        portfolio.add_stock(stock)
        stock.set_current_price(150.00)

        # Should work with different case
        portfolio.set_target_allocation({"AAPL": 1.0})
        plan = portfolio.rebalance()
        assert not plan.has_actions  # Already at 100%

    def test_invalid_allocation_sum(self):
        """Test that invalid allocation sum is caught."""
        portfolio = Portfolio()

        with pytest.raises(ValidationError, match="must sum to 1.0"):
            portfolio.set_target_allocation(
                {
                    "AAPL": 0.50,
                    "META": 0.30,  # Only 80%
                }
            )

    def test_negative_price_validation(self):
        """Test that negative prices are rejected."""
        stock = Stock("AAPL", quantity=100)

        with pytest.raises(ValidationError):
            stock.set_current_price(-100.00)

    def test_negative_quantity_validation(self):
        """Test that negative quantities are rejected."""
        with pytest.raises(ValidationError):
            _ = Stock("AAPL", quantity=-50)


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_rebalance_already_balanced(self):
        """Test rebalancing when already at target allocation."""
        portfolio = Portfolio()

        # Create perfectly balanced portfolio
        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)  # Value: $15,000

        meta = Stock("META", quantity=50)
        meta.set_current_price(300.00)  # Value: $15,000

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        # Set 50/50 target (already balanced)
        portfolio.set_target_allocation({"AAPL": 0.5, "META": 0.5})

        plan = portfolio.rebalance()

        # Should have no actions (within threshold)
        assert not plan.has_actions
        assert len(plan.buy) == 0
        assert len(plan.sell) == 0

    def test_fractional_shares(self):
        """Test that fractional shares are handled correctly."""
        portfolio = Portfolio()

        stock = Stock("AAPL", quantity=12.5)  # Fractional shares
        stock.set_current_price(200.00)
        portfolio.add_stock(stock)

        assert stock.get_position_value() == 2_500.00
        assert portfolio.get_total_value() == 2_500.00

    def test_very_small_allocations(self):
        """Test handling of very small allocation percentages."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=1000)
        aapl.set_current_price(150.00)

        meta = Stock("META", quantity=1)
        meta.set_current_price(150.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        # 99.9% AAPL, 0.1% META
        portfolio.set_target_allocation({"AAPL": 0.999, "META": 0.001})

        plan = portfolio.rebalance()
        portfolio.execute_rebalance(plan)

        final_alloc = portfolio.get_current_allocation()
        assert abs(final_alloc["AAPL"] - 0.999) < 0.001
        assert abs(final_alloc["META"] - 0.001) < 0.001


class TestPriceUpdates:
    """Test scenarios with price updates."""

    def test_rebalance_after_price_change(self):
        """Test rebalancing after stock prices change."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)

        meta = Stock("META", quantity=50)
        meta.set_current_price(300.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        portfolio.set_target_allocation({"AAPL": 0.5, "META": 0.5})

        # Initially balanced
        plan = portfolio.rebalance()
        assert not plan.has_actions

        # Price changes
        aapl.set_current_price(200.00)  # AAPL goes up
        meta.set_current_price(250.00)  # META goes down

        # Now unbalanced
        plan = portfolio.rebalance()
        assert plan.has_actions

        # AAPL is now worth more, should sell some
        assert "AAPL" in plan.sell
        assert "META" in plan.buy


class TestMultipleRebalances:
    """Test multiple rebalancing operations."""

    def test_sequential_rebalances(self):
        """Test performing multiple rebalances sequentially."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)

        meta = Stock("META", quantity=100)
        meta.set_current_price(150.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        # First rebalance: 60/40
        portfolio.set_target_allocation({"AAPL": 0.6, "META": 0.4})

        plan1 = portfolio.rebalance()
        portfolio.execute_rebalance(plan1)

        alloc1 = portfolio.get_current_allocation()
        assert abs(alloc1["AAPL"] - 0.6) < 0.0001

        # Second rebalance: 40/60 (reverse)
        portfolio.set_target_allocation({"AAPL": 0.4, "META": 0.6})

        plan2 = portfolio.rebalance()
        portfolio.execute_rebalance(plan2)

        alloc2 = portfolio.get_current_allocation()
        assert abs(alloc2["AAPL"] - 0.4) < 0.0001
        assert abs(alloc2["META"] - 0.6) < 0.0001


class TestPortfolioSummary:
    """Test portfolio summary generation."""

    def test_summary_includes_all_info(self):
        """Test that summary includes all relevant information."""
        portfolio = Portfolio()

        aapl = Stock("AAPL", quantity=100)
        aapl.set_current_price(150.00)

        meta = Stock("META", quantity=50)
        meta.set_current_price(300.00)

        portfolio.add_stock(aapl)
        portfolio.add_stock(meta)

        portfolio.set_target_allocation({"AAPL": 0.5, "META": 0.5})

        summary = portfolio.get_summary()

        # Check for key information
        assert "PORTFOLIO SUMMARY" in summary
        assert "Total Value" in summary
        assert "AAPL" in summary
        assert "META" in summary
        assert "Target Allocation" in summary
        assert "100" in summary  # AAPL quantity
        assert "50" in summary  # META quantity
