"""Command-line interface for dividend tracker."""

import click
from tabulate import tabulate
from dividend_tracker.tracker import DividendTracker


@click.group()
@click.pass_context
def cli(ctx):
    """Dividend Tracker - Monitor your dividend income."""
    ctx.ensure_object(dict)
    ctx.obj["tracker"] = DividendTracker()


@cli.command()
@click.argument("symbol")
@click.option("--shares", "-s", required=True, type=float, help="Number of shares")
@click.option("--price", "-p", required=True, type=float, help="Purchase price per share")
@click.pass_context
def add(ctx, symbol: str, shares: float, price: float):
    """Add a stock holding to your portfolio."""
    tracker = ctx.obj["tracker"]
    holding = tracker.add_holding(symbol, shares, price)
    click.echo(f"Added {symbol.upper()}: {shares} shares @ ${price:.2f}")
    click.echo(f"  Total cost basis: ${holding['cost_basis']:.2f}")
    click.echo(f"  Average price: ${holding['average_price']:.2f}")


@cli.command()
@click.argument("symbol")
@click.pass_context
def remove(ctx, symbol: str):
    """Remove a stock holding from your portfolio."""
    tracker = ctx.obj["tracker"]
    if tracker.remove_holding(symbol):
        click.echo(f"Removed {symbol.upper()} from portfolio")
    else:
        click.echo(f"No holding found for {symbol.upper()}", err=True)


@cli.command()
@click.argument("symbol")
@click.option("--amount", "-a", required=True, type=float, help="Dividend amount per share")
@click.option("--date", "-d", default=None, help="Payment date (YYYY-MM-DD)")
@click.pass_context
def dividend(ctx, symbol: str, amount: float, date: str):
    """Log a dividend payment."""
    tracker = ctx.obj["tracker"]
    try:
        record = tracker.log_dividend(symbol, amount, date)
        click.echo(f"Logged dividend for {symbol.upper()}:")
        click.echo(f"  ${amount:.4f}/share x {record['shares']} shares = ${record['total_amount']:.2f}")
        click.echo(f"  Date: {record['date']}")
    except ValueError as e:
        click.echo(str(e), err=True)


@cli.command()
@click.pass_context
def holdings(ctx):
    """Display all current stock holdings."""
    tracker = ctx.obj["tracker"]
    holdings_data = tracker.get_holdings()
    
    if not holdings_data:
        click.echo("No holdings found. Add some with 'add' command.")
        return
    
    table_data = []
    total_cost = 0
    
    for symbol, data in sorted(holdings_data.items()):
        table_data.append([
            symbol,
            f"{data['shares']:.2f}",
            f"${data['average_price']:.2f}",
            f"${data['cost_basis']:.2f}"
        ])
        total_cost += data['cost_basis']
    
    click.echo(tabulate(
        table_data,
        headers=["Symbol", "Shares", "Avg Price", "Cost Basis"],
        tablefmt="simple"
    ))
    click.echo(f"\nTotal Portfolio Cost: ${total_cost:.2f}")


@cli.command()
@click.pass_context
def yields(ctx):
    """Display dividend yield calculations for all holdings."""
    tracker = ctx.obj["tracker"]
    yield_data = tracker.calculate_yields()
    
    if not yield_data:
        click.echo("No holdings found.")
        return
    
    table_data = []
    total_income = 0
    
    for symbol, data in sorted(yield_data.items()):
        table_data.append([
            symbol,
            f"${data['annual_dividends_per_share']:.4f}",
            f"{data['yield_on_cost']:.2f}%",
            f"${data['total_annual_income']:.2f}"
        ])
        total_income += data['total_annual_income']
    
    click.echo(tabulate(
        table_data,
        headers=["Symbol", "Annual Div/Share", "Yield on Cost", "Annual Income"],
        tablefmt="simple"
    ))
    click.echo(f"\nTotal Annual Income (YTD): ${total_income:.2f}")


@cli.command()
@click.option("--monthly", "-m", is_flag=True, help="Show monthly breakdown")
@click.option("--yearly", "-y", is_flag=True, help="Show yearly breakdown")
@click.pass_context
def summary(ctx, monthly: bool, yearly: bool):
    """Generate dividend income summary."""
    tracker = ctx.obj["tracker"]
    
    period = "monthly" if monthly else "yearly"
    summary_data = tracker.get_summary(period)
    
    if not summary_data:
        click.echo("No dividend data found.")
        return
    
    click.echo(f"\nDividend Income Summary ({period.title()})\n" + "=" * 40)
    
    for period_key, data in summary_data.items():
        total = data.pop("_total")
        click.echo(f"\n{period_key}: ${total:.2f}")
        for symbol, amount in sorted(data.items()):
            click.echo(f"  {symbol}: ${amount:.2f}")


@cli.command()
@click.option("--symbol", "-s", default=None, help="Filter by stock symbol")
@click.pass_context
def history(ctx, symbol: str):
    """Show dividend payment history."""
    tracker = ctx.obj["tracker"]
    dividends = tracker.get_dividends(symbol)
    
    if not dividends:
        click.echo("No dividend history found.")
        return
    
    table_data = [
        [d["date"], d["symbol"], f"${d['amount_per_share']:.4f}", f"${d['total_amount']:.2f}"]
        for d in dividends
    ]
    
    click.echo(tabulate(
        table_data,
        headers=["Date", "Symbol", "Per Share", "Total"],
        tablefmt="simple"
    ))


if __name__ == "__main__":
    cli()