"""Core dividend tracking functionality."""

from datetime import date
from decimal import Decimal
from typing import Optional

from .models import StockHolding, DividendPayment, Portfolio


class DividendTracker:
    """Main class for tracking dividend payments and calculating yields."""
    
    def __init__(self):
        self.portfolio = Portfolio()
        self.dividends: list[DividendPayment] = []
    
    def add_holding(
        self,
        symbol: str,
        shares: float,
        purchase_price: float,
        purchase_date: Optional[date] = None,
        name: Optional[str] = None
    ) -> StockHolding:
        """Add a new stock holding to the portfolio."""
        holding = StockHolding(
            symbol=symbol,
            shares=Decimal(str(shares)),
            purchase_price=Decimal(str(purchase_price)),
            purchase_date=purchase_date or date.today(),
            name=name
        )
        self.portfolio.add_holding(holding)
        return holding
    
    def remove_holding(self, symbol: str) -> Optional[StockHolding]:
        """Remove a holding from the portfolio."""
        return self.portfolio.remove_holding(symbol)
    
    def log_dividend(
        self,
        symbol: str,
        amount_per_share: float,
        payment_date: Optional[date] = None,
        shares_held: Optional[float] = None,
        ex_date: Optional[date] = None
    ) -> DividendPayment:
        """Log a dividend payment."""
        symbol = symbol.upper()
        
        if shares_held is None:
            holding = self.portfolio.get_holding(symbol)
            if holding:
                shares_held = float(holding.shares)
            else:
                raise ValueError(f"No holding found for {symbol}. Please specify shares_held.")
        
        dividend = DividendPayment(
            symbol=symbol,
            amount_per_share=Decimal(str(amount_per_share)),
            payment_date=payment_date or date.today(),
            shares_held=Decimal(str(shares_held)),
            ex_date=ex_date
        )
        self.dividends.append(dividend)
        return dividend
    
    def calculate_yield(
        self,
        symbol: Optional[str] = None,
        year: Optional[int] = None
    ) -> Decimal:
        """Calculate dividend yield percentage."""
        if symbol:
            symbol = symbol.upper()
            holding = self.portfolio.get_holding(symbol)
            if not holding:
                return Decimal('0')
            
            dividends = [
                d for d in self.dividends
                if d.symbol == symbol
                and (year is None or d.payment_date.year == year)
            ]
            total_dividends = sum((d.total_amount for d in dividends), Decimal('0'))
            
            if holding.cost_basis == 0:
                return Decimal('0')
            
            return (total_dividends / holding.cost_basis) * 100
        else:
            if self.portfolio.total_cost_basis == 0:
                return Decimal('0')
            
            dividends = [
                d for d in self.dividends
                if year is None or d.payment_date.year == year
            ]
            total_dividends = sum((d.total_amount for d in dividends), Decimal('0'))
            
            return (total_dividends / self.portfolio.total_cost_basis) * 100
    
    def get_dividends_for_period(
        self,
        start_date: date,
        end_date: date,
        symbol: Optional[str] = None
    ) -> list[DividendPayment]:
        """Get all dividends within a date range."""
        dividends = self.dividends
        
        if symbol:
            symbol = symbol.upper()
            dividends = [d for d in dividends if d.symbol == symbol]
        
        return [
            d for d in dividends
            if start_date <= d.payment_date <= end_date
        ]
    
    def total_dividends(
        self,
        symbol: Optional[str] = None,
        year: Optional[int] = None
    ) -> Decimal:
        """Calculate total dividend income."""
        dividends = self.dividends
        
        if symbol:
            symbol = symbol.upper()
            dividends = [d for d in dividends if d.symbol == symbol]
        
        if year:
            dividends = [d for d in dividends if d.payment_date.year == year]
        
        return sum((d.total_amount for d in dividends), Decimal('0'))
