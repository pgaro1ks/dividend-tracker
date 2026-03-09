"""Tests for dividend tracker functionality."""

import pytest
from decimal import Decimal
from datetime import datetime

from dividend_tracker.tracker import DividendTracker, ValidationError


class TestDividendTracker:
    """Test cases for DividendTracker class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = DividendTracker()
    
    def test_add_holding_success(self):
        """Test adding a valid holding."""
        holding = self.tracker.add_holding("AAPL", Decimal("10"), Decimal("150.00"))
        
        assert holding.symbol == "AAPL"
        assert holding.shares == Decimal("10")
        assert holding.purchase_price == Decimal("150.00")
    
    def test_add_holding_normalizes_symbol(self):
        """Test that symbol is normalized to uppercase."""
        holding = self.tracker.add_holding("aapl", Decimal("10"), Decimal("150.00"))
        assert holding.symbol == "AAPL"
    
    def test_add_holding_negative_shares_raises(self):
        """Test that negative shares raises ValidationError."""
        with pytest.raises(ValidationError, match="Shares must be a positive number"):
            self.tracker.add_holding("AAPL", Decimal("-10"), Decimal("150.00"))
    
    def test_add_holding_zero_shares_raises(self):
        """Test that zero shares raises ValidationError."""
        with pytest.raises(ValidationError, match="Shares must be a positive number"):
            self.tracker.add_holding("AAPL", Decimal("0"), Decimal("150.00"))
    
    def test_add_holding_negative_price_raises(self):
        """Test that negative purchase price raises ValidationError."""
        with pytest.raises(ValidationError, match="Purchase price must be a positive number"):
            self.tracker.add_holding("AAPL", Decimal("10"), Decimal("-150.00"))
    
    def test_add_holding_zero_price_raises(self):
        """Test that zero purchase price raises ValidationError."""
        with pytest.raises(ValidationError, match="Purchase price must be a positive number"):
            self.tracker.add_holding("AAPL", Decimal("10"), Decimal("0"))
    
    def test_add_holding_empty_symbol_raises(self):
        """Test that empty symbol raises ValidationError."""
        with pytest.raises(ValidationError, match="Symbol cannot be empty"):
            self.tracker.add_holding("", Decimal("10"), Decimal("150.00"))
    
    def test_log_dividend_success(self):
        """Test logging a valid dividend."""
        self.tracker.add_holding("AAPL", Decimal("10"), Decimal("150.00"))
        payment = self.tracker.log_dividend("AAPL", Decimal("0.50"))
        
        assert payment.symbol == "AAPL"
        assert payment.amount_per_share == Decimal("0.50")
        assert payment.total_amount == Decimal("5.00")
    
    def test_log_dividend_negative_amount_raises(self):
        """Test that negative dividend amount raises ValidationError."""
        self.tracker.add_holding("AAPL", Decimal("10"), Decimal("150.00"))
        
        with pytest.raises(ValidationError, match="Dividend amount must be a positive number"):
            self.tracker.log_dividend("AAPL", Decimal("-0.50"))
    
    def test_log_dividend_zero_amount_raises(self):
        """Test that zero dividend amount raises ValidationError."""
        self.tracker.add_holding("AAPL", Decimal("10"), Decimal("150.00"))
        
        with pytest.raises(ValidationError, match="Dividend amount must be a positive number"):
            self.tracker.log_dividend("AAPL", Decimal("0"))
    
    def test_log_dividend_unknown_symbol_raises(self):
        """Test that logging dividend for unknown symbol raises KeyError."""
        with pytest.raises(KeyError):
            self.tracker.log_dividend("UNKNOWN", Decimal("0.50"))
    
    def test_calculate_yield_success(self):
        """Test yield calculation."""
        self.tracker.add_holding("AAPL", Decimal("10"), Decimal("100.00"))
        self.tracker.log_dividend("AAPL", Decimal("1.00"))
        self.tracker.log_dividend("AAPL", Decimal("1.00"))
        
        yield_pct = self.tracker.calculate_yield("AAPL")
        assert yield_pct == Decimal("2.00")
    
    def test_calculate_yield_no_dividends(self):
        """Test yield calculation with no dividends returns zero."""
        self.tracker.add_holding("AAPL", Decimal("10"), Decimal("100.00"))
        
        yield_pct = self.tracker.calculate_yield("AAPL")
        assert yield_pct == Decimal("0")
    
    def test_calculate_yield_unknown_symbol_raises(self):
        """Test that calculating yield for unknown symbol raises KeyError."""
        with pytest.raises(KeyError):
            self.tracker.calculate_yield("UNKNOWN")
    
    def test_remove_holding_success(self):
        """Test removing an existing holding."""
        self.tracker.add_holding("AAPL", Decimal("10"), Decimal("150.00"))
        
        result = self.tracker.remove_holding("AAPL")
        
        assert result is True
        assert self.tracker.get_holding("AAPL") is None
    
    def test_remove_holding_not_found(self):
        """Test removing a non-existent holding returns False."""
        result = self.tracker.remove_holding("UNKNOWN")
        assert result is False
    
    def test_list_holdings(self):
        """Test listing all holdings."""
        self.tracker.add_holding("AAPL", Decimal("10"), Decimal("150.00"))
        self.tracker.add_holding("GOOGL", Decimal("5"), Decimal("2800.00"))
        
        holdings = self.tracker.list_holdings()
        
        assert len(holdings) == 2
        symbols = [h.symbol for h in holdings]
        assert "AAPL" in symbols
        assert "GOOGL" in symbols
