# Dividend Tracker API Reference

## DividendTracker Class

The main class for managing dividend tracking.

### Constructor

```python
DividendTracker(data_path: Optional[str] = None)
```

**Parameters:**
- `data_path`: Optional path to JSON data file. Defaults to `~/.dividend_tracker/data.json`

### Methods

#### add_holding

```python
add_holding(
    symbol: str,
    shares: float,
    purchase_price: float,
    purchase_date: Optional[date] = None
) -> Holding
```

Add a new stock holding to the portfolio.

**Parameters:**
- `symbol`: Stock ticker symbol (e.g., "AAPL")
- `shares`: Number of shares purchased
- `purchase_price`: Price per share at purchase
- `purchase_date`: Date of purchase (defaults to today)

**Returns:** The created `Holding` object

**Raises:** `ValueError` if symbol is empty or shares/price are negative

---

#### remove_holding

```python
remove_holding(symbol: str) -> bool
```

Remove a holding from the portfolio.

**Parameters:**
- `symbol`: Stock ticker symbol to remove

**Returns:** `True` if removed, `False` if not found

---

#### update_holding

```python
update_holding(
    symbol: str,
    shares: Optional[float] = None,
    purchase_price: Optional[float] = None
) -> Holding
```

Update an existing holding.

**Parameters:**
- `symbol`: Stock ticker symbol
- `shares`: New share count (optional)
- `purchase_price`: New average purchase price (optional)

**Returns:** The updated `Holding` object

**Raises:** `KeyError` if holding not found

---

#### log_dividend

```python
log_dividend(
    symbol: str,
    amount: float,
    payment_date: Optional[date] = None
) -> Dividend
```

Log a dividend payment.

**Parameters:**
- `symbol`: Stock ticker symbol
- `amount`: Dividend amount per share
- `payment_date`: Date of payment (defaults to today)

**Returns:** The created `Dividend` object

**Raises:** `KeyError` if no holding exists for symbol

---

#### calculate_yield

```python
calculate_yield(symbol: str, period: str = "annual") -> float
```

Calculate dividend yield for a holding.

**Parameters:**
- `symbol`: Stock ticker symbol
- `period`: "annual" or "trailing" (trailing 12 months)

**Returns:** Yield as a percentage (e.g., 2.5 for 2.5%)

---

#### monthly_summary

```python
monthly_summary(year: int, month: int) -> dict
```

Get dividend income summary for a specific month.

**Parameters:**
- `year`: Year (e.g., 2024)
- `month`: Month (1-12)

**Returns:** Dictionary with:
- `total_income`: Total dividend income
- `by_symbol`: Income breakdown by stock
- `payment_count`: Number of payments received

---

#### yearly_summary

```python
yearly_summary(year: int) -> dict
```

Get dividend income summary for a full year.

**Parameters:**
- `year`: Year (e.g., 2024)

**Returns:** Dictionary with:
- `total_income`: Total dividend income
- `by_symbol`: Income breakdown by stock
- `by_month`: Income breakdown by month
- `average_yield`: Portfolio average yield

---

#### get_portfolio

```python
get_portfolio() -> List[Holding]
```

Get all holdings in the portfolio.

**Returns:** List of `Holding` objects

---

#### get_dividends

```python
get_dividends(symbol: Optional[str] = None) -> List[Dividend]
```

Get dividend history.

**Parameters:**
- `symbol`: Optional filter by stock symbol

**Returns:** List of `Dividend` objects
