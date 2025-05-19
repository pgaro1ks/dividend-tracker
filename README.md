# Dividend Tracker

A simple utility to track dividend payments and calculate annual yield from your stock holdings.

## Features

- **Portfolio Management**: Add and manage stock holdings with purchase price and share count
- **Dividend Logging**: Log dividend payments and automatically calculate yield percentages
- **Income Reports**: Generate monthly and yearly dividend income summaries

## Installation

```bash
pip install -e .
```

Or install dependencies directly:

```bash
pip install -r requirements.txt
```

## Quick Start

### Command Line Interface

```bash
# Add a stock holding
dividend-tracker add AAPL --shares 100 --price 150.00

# Log a dividend payment
dividend-tracker dividend AAPL --amount 0.24 --date 2024-01-15

# View your portfolio
dividend-tracker portfolio

# Generate income summary
dividend-tracker summary --year 2024
dividend-tracker summary --month 2024-01
```

### Python API

```python
from dividend_tracker import DividendTracker
from datetime import date

# Initialize tracker
tracker = DividendTracker()

# Add holdings
tracker.add_holding("AAPL", shares=100, purchase_price=150.00)
tracker.add_holding("MSFT", shares=50, purchase_price=300.00)

# Log dividends
tracker.log_dividend("AAPL", amount=0.24, date=date(2024, 1, 15))
tracker.log_dividend("MSFT", amount=0.75, date=date(2024, 1, 20))

# Calculate yield
yield_pct = tracker.calculate_yield("AAPL")
print(f"AAPL Yield: {yield_pct:.2f}%")

# Get summaries
monthly = tracker.monthly_summary(2024, 1)
yearly = tracker.yearly_summary(2024)

print(f"January 2024 Income: ${monthly['total_income']:.2f}")
print(f"2024 Total Income: ${yearly['total_income']:.2f}")
```

## Data Storage

By default, dividend tracker stores data in `~/.dividend_tracker/data.json`. You can specify a custom path:

```python
tracker = DividendTracker(data_path="/path/to/data.json")
```

Or via CLI:

```bash
dividend-tracker --data-file /path/to/data.json portfolio
```

## Models

### Holding

Represents a stock holding in your portfolio:

| Field | Type | Description |
|-------|------|-------------|
| symbol | str | Stock ticker symbol |
| shares | float | Number of shares owned |
| purchase_price | float | Average purchase price per share |
| purchase_date | date | Date of purchase |

### Dividend

Represents a dividend payment:

| Field | Type | Description |
|-------|------|-------------|
| symbol | str | Stock ticker symbol |
| amount | float | Dividend amount per share |
| payment_date | date | Date dividend was paid |
| shares_at_payment | float | Shares owned at time of payment |

## Yield Calculation

Annual yield is calculated as:

```
Yield % = (Annual Dividends per Share / Purchase Price) * 100
```

The tracker automatically annualizes dividend payments based on payment frequency.

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
