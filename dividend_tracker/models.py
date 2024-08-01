"""Data models for dividend tracking."""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional
from decimal import Decimal


@dataclass
class StockHolding:
    """Represents a stock holding in the portfolio."""
    
    symbol: str
    shares: Decimal
    purchase_price: Decimal
    purchase_date: date
    name: Optional[str] = None
    
    def __post_init__(self):
        self.symbol = self.symbol.upper()
        if isinstance(self.shares, (int, float)):
            self.shares = Decimal(str(self.shares))
        if isinstance(self.purchase_price, (int, float)):
            self.purchase_price = Decimal(str(self.purchase_price))
    
    @property
    def cost_basis(self) -> Decimal:
        """Calculate total cost basis for this holding."""
        return self.shares * self.purchase_price
    
    def __repr__(self) -> str:
        return f"StockHolding({self.symbol}, {self.shares} shares @ ${self.purchase_price})"


@dataclass
class DividendPayment:
    """Represents a dividend payment received."""
    
    symbol: str
    amount_per_share: Decimal
    payment_date: date
    shares_held: Decimal
    ex_date: Optional[date] = None
    
    def __post_init__(self):
        self.symbol = self.symbol.upper()
        if isinstance(self.amount_per_share, (int, float)):
            self.amount_per_share = Decimal(str(self.amount_per_share))
        if isinstance(self.shares_held, (int, float)):
            self.shares_held = Decimal(str(self.shares_held))
    
    @property
    def total_amount(self) -> Decimal:
        """Calculate total dividend payment amount."""
        return self.amount_per_share * self.shares_held
    
    def __repr__(self) -> str:
        return f"DividendPayment({self.symbol}, ${self.amount_per_share}/share on {self.payment_date})"


@dataclass
class Portfolio:
    """Container for all stock holdings."""
    
    holdings: dict[str, StockHolding] = field(default_factory=dict)
    
    def add_holding(self, holding: StockHolding) -> None:
        """Add or update a stock holding."""
        self.holdings[holding.symbol] = holding
    
    def remove_holding(self, symbol: str) -> Optional[StockHolding]:
        """Remove a holding from the portfolio."""
        return self.holdings.pop(symbol.upper(), None)
    
    def get_holding(self, symbol: str) -> Optional[StockHolding]:
        """Get a holding by symbol."""
        return self.holdings.get(symbol.upper())
    
    @property
    def total_cost_basis(self) -> Decimal:
        """Calculate total cost basis across all holdings."""
        return sum((h.cost_basis for h in self.holdings.values()), Decimal('0'))
    
    def __len__(self) -> int:
        return len(self.holdings)
    
    def __iter__(self):
        return iter(self.holdings.values())
