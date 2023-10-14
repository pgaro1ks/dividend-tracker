"""Core dividend tracking functionality."""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict


class DividendTracker:
    """Manages stock holdings and dividend payments."""
    
    def __init__(self, data_path: Optional[Path] = None):
        """Initialize tracker with optional custom data path."""
        if data_path is None:
            data_path = Path.home() / ".dividend_tracker" / "data.json"
        self.data_path = data_path
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        self._load_data()
    
    def _load_data(self) -> None:
        """Load existing data from JSON file."""
        if self.data_path.exists():
            with open(self.data_path, "r") as f:
                self.data = json.load(f)
        else:
            self.data = {"holdings": {}, "dividends": []}
    
    def _save_data(self) -> None:
        """Persist data to JSON file."""
        with open(self.data_path, "w") as f:
            json.dump(self.data, f, indent=2, default=str)
    
    def add_holding(self, symbol: str, shares: float, purchase_price: float) -> Dict:
        """Add or update a stock holding.
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL')
            shares: Number of shares owned
            purchase_price: Price per share at purchase
            
        Returns:
            The updated holding record
        """
        symbol = symbol.upper()
        cost_basis = shares * purchase_price
        
        if symbol in self.data["holdings"]:
            # Average down/up existing position
            existing = self.data["holdings"][symbol]
            total_shares = existing["shares"] + shares
            total_cost = existing["cost_basis"] + cost_basis
            avg_price = total_cost / total_shares
            
            self.data["holdings"][symbol] = {
                "shares": total_shares,
                "average_price": round(avg_price, 4),
                "cost_basis": round(total_cost, 2),
                "added_date": existing["added_date"]
            }
        else:
            self.data["holdings"][symbol] = {
                "shares": shares,
                "average_price": purchase_price,
                "cost_basis": round(cost_basis, 2),
                "added_date": datetime.now().isoformat()
            }
        
        self._save_data()
        return self.data["holdings"][symbol]
    
    def remove_holding(self, symbol: str) -> bool:
        """Remove a stock holding entirely."""
        symbol = symbol.upper()
        if symbol in self.data["holdings"]:
            del self.data["holdings"][symbol]
            self._save_data()
            return True
        return False
    
    def log_dividend(self, symbol: str, amount_per_share: float, 
                     date: Optional[str] = None) -> Dict:
        """Log a dividend payment.
        
        Args:
            symbol: Stock ticker symbol
            amount_per_share: Dividend amount per share
            date: Payment date (YYYY-MM-DD format), defaults to today
            
        Returns:
            The dividend record
        """
        symbol = symbol.upper()
        if symbol not in self.data["holdings"]:
            raise ValueError(f"No holding found for {symbol}")
        
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        shares = self.data["holdings"][symbol]["shares"]
        total_amount = shares * amount_per_share
        
        dividend_record = {
            "symbol": symbol,
            "amount_per_share": amount_per_share,
            "total_amount": round(total_amount, 2),
            "shares": shares,
            "date": date
        }
        
        self.data["dividends"].append(dividend_record)
        self._save_data()
        return dividend_record
    
    def get_holdings(self) -> Dict:
        """Get all current holdings."""
        return self.data["holdings"]
    
    def get_dividends(self, symbol: Optional[str] = None) -> List[Dict]:
        """Get dividend history, optionally filtered by symbol."""
        dividends = self.data["dividends"]
        if symbol:
            dividends = [d for d in dividends if d["symbol"] == symbol.upper()]
        return sorted(dividends, key=lambda x: x["date"], reverse=True)
    
    def calculate_yields(self) -> Dict[str, Dict]:
        """Calculate dividend yield for each holding.
        
        Returns:
            Dict mapping symbol to yield information
        """
        yields = {}
        current_year = datetime.now().year
        
        for symbol, holding in self.data["holdings"].items():
            # Get dividends for this symbol in current year
            symbol_dividends = [
                d for d in self.data["dividends"]
                if d["symbol"] == symbol and d["date"].startswith(str(current_year))
            ]
            
            annual_dividends = sum(d["amount_per_share"] for d in symbol_dividends)
            cost_basis_per_share = holding["average_price"]
            
            yield_on_cost = (annual_dividends / cost_basis_per_share * 100) if cost_basis_per_share > 0 else 0
            
            yields[symbol] = {
                "annual_dividends_per_share": round(annual_dividends, 4),
                "cost_basis_per_share": cost_basis_per_share,
                "yield_on_cost": round(yield_on_cost, 2),
                "total_annual_income": round(annual_dividends * holding["shares"], 2)
            }
        
        return yields
    
    def get_summary(self, period: str = "yearly") -> Dict:
        """Generate dividend income summary.
        
        Args:
            period: 'monthly' or 'yearly'
            
        Returns:
            Dict with summarized dividend data
        """
        summary = defaultdict(lambda: defaultdict(float))
        
        for dividend in self.data["dividends"]:
            date = datetime.strptime(dividend["date"], "%Y-%m-%d")
            
            if period == "monthly":
                key = date.strftime("%Y-%m")
            else:
                key = str(date.year)
            
            summary[key][dividend["symbol"]] += dividend["total_amount"]
            summary[key]["_total"] += dividend["total_amount"]
        
        # Convert to regular dict and round values
        result = {}
        for period_key, symbols in sorted(summary.items()):
            result[period_key] = {
                k: round(v, 2) for k, v in symbols.items()
            }
        
        return result