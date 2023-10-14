# Dividend Tracker

A simple command-line utility to track dividend payments from your stock holdings and calculate annual yield percentages.

## Installation

```bash
pip install -e .
```

Or install dependencies directly:

```bash
pip install -r requirements.txt
```

## Usage

### Add a stock holding

```bash
python -m dividend_tracker add AAPL --shares 100 --price 150.00
python -m dividend_tracker add MSFT --shares 50 --price 280.00
```

### Log a dividend payment

```bash
python -m dividend_tracker dividend AAPL --amount 0.24 --date 2024-01-15
python -m dividend_tracker dividend MSFT --amount 0.75 --date 2024-01-10
```

### View your holdings

```bash
python -m dividend_tracker holdings
```

### Generate income summaries

```bash
python -m dividend_tracker summary --monthly
python -m dividend_tracker summary --yearly
```

### View yield calculations

```bash
python -m dividend_tracker yields
```

## Data Storage

All data is stored locally in `~/.dividend_tracker/data.json`.

## License

MIT License