"""
Currency conversion utilities
"""
from decimal import Decimal
from typing import Union

# USD to INR conversion rate (as of 2024, approximately 83 INR per USD)
# This can be updated or fetched from an API in production
USD_TO_INR_RATE = Decimal("83.00")


def usd_to_inr(usd_amount: Union[Decimal, float]) -> Decimal:
    """Convert USD amount to Indian Rupees"""
    if isinstance(usd_amount, float):
        usd_amount = Decimal(str(usd_amount))
    return (usd_amount * USD_TO_INR_RATE).quantize(Decimal("0.01"))


def inr_to_usd(inr_amount: Union[Decimal, float]) -> Decimal:
    """Convert Indian Rupees to USD"""
    if isinstance(inr_amount, float):
        inr_amount = Decimal(str(inr_amount))
    return (inr_amount / USD_TO_INR_RATE).quantize(Decimal("0.01"))


def format_currency(amount: Union[Decimal, float], currency: str = "INR") -> str:
    """Format amount as currency string"""
    if isinstance(amount, float):
        amount = Decimal(str(amount))
    
    if currency == "INR":
        return f"₹{amount:,.2f}"
    elif currency == "USD":
        return f"${amount:,.2f}"
    else:
        return f"{amount:,.2f} {currency}"


def format_inr(amount: Union[Decimal, float]) -> str:
    """Format amount as Indian Rupees"""
    return format_currency(amount, "INR")

