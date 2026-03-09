"""Core dividend tracking functionality."""

from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Optional

from .models import Holding, DividendPayment, DividendSummary


class ValidationError(Exception):
    """Raised when input validation fails."""
    pass


class DividendTracker:
    """Main class for tracking dividend payments and calculating yields."""
    
    def __init__(self):
        self._holdings: dict[str, Holding] = {}
        self._dividends: list[DividendPayment] = []
    
    def add_holding(self, symbol: str, shares: Decimal, purchase_price: Decimal) -> Holding:
        """Add a new stock holding to track.
        
        Args:
            symbol: Stock ticker symbol
            shares: Number of shares owned
            purchase_price: Price per share at purchase
            
        Returns:
            The created Holding object
            
        Raises:
            ValidationError: If shares or purchase_price are invalid
        """
        symbol = symbol.upper().strip()
        
        if shares <= 0:
            raise ValidationError("Shares must be a positive number")
        if purchase_price <= 0:
            raise ValidationError("Purchase price must be a positive number")
        if not symbol:
            raise ValidationError("Symbol cannot be empty")
        
        holding = Holding(
            symbol=symbol,
            shares=shares,
            purchase_price=purchase_price,
            date_added=datetime.now()
        )
        self._holdings[symbol] = holding
        return holding
    
    def remove_holding(self, symbol: str) -> bool:
        """Remove a holding from tracking.
        
        Args:
            symbol: Stock ticker symbol to remove
            
        Returns:
            True if holding was removed, False if not found
        """
        symbol = symbol.upper().strip()
        if symbol in self._holdings:
            del self._holdings[symbol]
            return True
        return False
    
    def get_holding(self, symbol: str) -> Optional[Holding]:
        """Get a specific holding by symbol."""
        return self._holdings.get(symbol.upper().strip())
    
    def list_holdings(self) -> list[Holding]:
        """Get all holdings."""
        return list(self._holdings.values())
    
    def log_dividend(self, symbol: str, amount_per_share: Decimal,
                     payment_date: Optional[datetime] = None) -> DividendPayment:
        """Log a dividend payment for a holding.
        
        Args:
            symbol: Stock ticker symbol
            amount_per_share: Dividend amount per share
            payment_date: Date of payment (defaults to now)
            
        Returns:
            The created DividendPayment object
            
        Raises:
            ValidationError: If amount is invalid
            KeyError: If holding not found
        """
        symbol = symbol.upper().strip()
        
        if amount_per_share <= 0:
            raise ValidationError("Dividend amount must be a positive number")
        
        if symbol not in self._holdings:
            raise KeyError(f"No holding found for symbol: {symbol}")
        
        holding = self._holdings[symbol]
        total_amount = amount_per_share * holding.shares
        
        payment = DividendPayment(
            symbol=symbol,
            amount_per_share=amount_per_share,
            total_amount=total_amount,
            payment_date=payment_date or datetime.now()
        )
        self._dividends.append(payment)
        return payment
    
    def calculate_yield(self, symbol: str) -> Decimal:
        """Calculate the dividend yield for a holding.
        
        Yield = (Annual Dividends / Purchase Price) * 100
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Yield percentage as Decimal
            
        Raises:
            KeyError: If holding not found
        """
        symbol = symbol.upper().strip()
        
        if symbol not in self._holdings:
            raise KeyError(f"No holding found for symbol: {symbol}")
        
        holding = self._holdings[symbol]
        
        # Guard against division by zero
        if holding.purchase_price == 0:
            return Decimal('0')
        
        annual_dividends = self._get_annual_dividends(symbol)
        
        if annual_dividends == 0:
            return Decimal('0')
        
        yield_pct = (annual_dividends / holding.purchase_price) * 100
        return yield_pct.quantize(Decimal('0.01'))
    
    def _get_annual_dividends(self, symbol: str) -> Decimal:
        """Get total dividends for a symbol in the current year."""
        current_year = datetime.now().year
        total = Decimal('0')
        
        for payment in self._dividends:
            if payment.symbol == symbol and payment.payment_date.year == current_year:
                total += payment.amount_per_share
        
        return total
    
    def get_summary(self, year: Optional[int] = None,
                    month: Optional[int] = None) -> DividendSummary:
        """Generate a dividend income summary.
        
        Args:
            year: Filter by year (defaults to current year)
            month: Filter by month (optional)
            
        Returns:
            DividendSummary with totals and breakdown
        """
        year = year or datetime.now().year
        
        filtered_payments = [
            p for p in self._dividends
            if p.payment_date.year == year
            and (month is None or p.payment_date.month == month)
        ]
        
        total_income = sum((p.total_amount for p in filtered_payments), Decimal('0'))
        
        by_symbol: dict[str, Decimal] = {}
        for payment in filtered_payments:
            by_symbol[payment.symbol] = by_symbol.get(payment.symbol, Decimal('0')) + payment.total_amount
        
        return DividendSummary(
            year=year,
            month=month,
            total_income=total_income,
            by_symbol=by_symbol,
            payment_count=len(filtered_payments)
        )
