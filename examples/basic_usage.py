"""
Basic usage example for the Fintual portfolio management system.

This script demonstrates a simple rebalancing scenario.
"""

import sys
from pathlib import Path

# Add parent directory to path to import fintual
sys.path.insert(0, str(Path(__file__).parent.parent))

from fintual import Portfolio, Stock


def main():
    print("\n" + "=" * 70)
    print("FINTUAL PORTFOLIO REBALANCING EXAMPLE")
    print("=" * 70 + "\n")

    # Create a portfolio
    portfolio = Portfolio()

    # Create stocks with initial holdings
    print("Creating portfolio with initial holdings:")
    print("  - 50 shares of META at $350.00")
    print("  - 100 shares of AAPL at $180.00")
    print()

    meta = Stock("META", quantity=50)
    meta.set_current_price(350.00)

    aapl = Stock("AAPL", quantity=100)
    aapl.set_current_price(180.00)

    portfolio.add_stock(meta)
    portfolio.add_stock(aapl)

    # Show initial state
    print("INITIAL PORTFOLIO:")
    print(portfolio.get_summary())
    print()

    # Set target allocation
    print("Setting target allocation:")
    print("  - 40% META")
    print("  - 60% AAPL")
    print()

    portfolio.set_target_allocation({"META": 0.40, "AAPL": 0.60})

    # Show current vs target allocation
    current = portfolio.get_current_allocation()
    target = portfolio.target_allocation

    print("Allocation Comparison:")
    print("-" * 70)
    print(f"{'Stock':<10} {'Current':<15} {'Target':<15} {'Difference':<15}")
    print("-" * 70)
    for symbol in target.keys():
        curr_pct = current[symbol] * 100
        targ_pct = target[symbol] * 100
        diff = abs(curr_pct - targ_pct)
        print(f"{symbol:<10} {curr_pct:>13.2f}% {targ_pct:>13.2f}% {diff:>13.2f}%")
    print()

    # Calculate rebalance plan
    print("Calculating rebalance plan...")
    plan = portfolio.rebalance()

    if plan.has_actions:
        print("\nREBALANCE RECOMMENDATIONS:")
        print("-" * 70)

        if plan.buy:
            print("\nBUY:")
            for symbol, quantity in plan.buy.items():
                stock = portfolio.stocks[symbol]
                cost = quantity * stock.get_current_price()
                print(f"  {symbol}: {quantity:.2f} shares (${cost:,.2f})")

        if plan.sell:
            print("\nSELL:")
            for symbol, quantity in plan.sell.items():
                stock = portfolio.stocks[symbol]
                proceeds = quantity * stock.get_current_price()
                print(f"  {symbol}: {quantity:.2f} shares (${proceeds:,.2f})")
        print()

        # Execute rebalance
        print("Executing rebalance...")
        portfolio.execute_rebalance(plan)
        print("✓ Rebalance complete!")
    else:
        print("✓ Portfolio is already balanced (within threshold)")

    print()
    print("FINAL PORTFOLIO:")
    print(portfolio.get_summary())

    # Verify allocation
    final = portfolio.get_current_allocation()
    print("\nFinal Allocation Check:")
    print("-" * 70)
    for symbol in target.keys():
        final_pct = final[symbol] * 100
        target_pct = target[symbol] * 100
        diff = abs(final_pct - target_pct)
        status = "✓" if diff < 0.01 else "✗"
        print(f"{status} {symbol}: {final_pct:.2f}% (target: {target_pct:.2f}%)")

    print("\n" + "=" * 70)
    print("EXAMPLE COMPLETED SUCCESSFULLY")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
