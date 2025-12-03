"""
Payment processing with Strategy pattern
"""
from typing import Dict, Any, List
from decimal import Decimal
from ..core.interfaces import PaymentStrategy


class CreditCardPayment(PaymentStrategy):
    """Credit card payment strategy"""
    
    def process_payment(self, amount: Decimal, payment_info: Dict[str, Any]) -> bool:
        """Process credit card payment"""
        # In a real system, this would integrate with payment gateway
        card_number = payment_info.get("card_number", "")
        cvv = payment_info.get("cvv", "")
        expiry = payment_info.get("expiry", "")
        
        # Basic validation
        if not card_number or len(card_number.replace(" ", "")) < 13:
            return False
        if not cvv or len(cvv) != 3:
            return False
        if not expiry:
            return False
        
        # Simulate payment processing
        print(f"Processing credit card payment of ${amount:.2f}")
        print(f"Card ending in: {card_number[-4:]}")
        return True
    
    def get_payment_method_name(self) -> str:
        return "Credit Card"


class PayPalPayment(PaymentStrategy):
    """PayPal payment strategy"""
    
    def process_payment(self, amount: Decimal, payment_info: Dict[str, Any]) -> bool:
        """Process PayPal payment"""
        email = payment_info.get("email", "")
        password = payment_info.get("password", "")
        
        if not email or "@" not in email:
            return False
        if not password:
            return False
        
        # Simulate payment processing
        print(f"Processing PayPal payment of ${amount:.2f}")
        print(f"PayPal account: {email}")
        return True
    
    def get_payment_method_name(self) -> str:
        return "PayPal"


class BankTransferPayment(PaymentStrategy):
    """Bank transfer payment strategy"""
    
    def process_payment(self, amount: Decimal, payment_info: Dict[str, Any]) -> bool:
        """Process bank transfer payment"""
        account_number = payment_info.get("account_number", "")
        routing_number = payment_info.get("routing_number", "")
        
        if not account_number or len(account_number) < 8:
            return False
        if not routing_number or len(routing_number) != 9:
            return False
        
        # Simulate payment processing
        print(f"Processing bank transfer of ₹{amount:.2f}")
        print(f"Account ending in: {account_number[-4:]}")
        return True
    
    def get_payment_method_name(self) -> str:
        return "Bank Transfer"


class GooglePayPayment(PaymentStrategy):
    """Google Pay UPI payment strategy"""
    
    def process_payment(self, amount: Decimal, payment_info: Dict[str, Any]) -> bool:
        """Process Google Pay UPI payment"""
        upi_id = payment_info.get("upi_id", "")
        pin = payment_info.get("pin", "")
        
        # UPI ID validation (format: name@paytm, name@ybl, etc.)
        if not upi_id or "@" not in upi_id:
            return False
        if not pin or len(pin) < 4:
            return False
        
        # Simulate payment processing
        print(f"Processing Google Pay UPI payment of ₹{amount:.2f}")
        print(f"UPI ID: {upi_id}")
        return True
    
    def get_payment_method_name(self) -> str:
        return "Google Pay"


class PhonePePayment(PaymentStrategy):
    """PhonePe UPI payment strategy"""
    
    def process_payment(self, amount: Decimal, payment_info: Dict[str, Any]) -> bool:
        """Process PhonePe UPI payment"""
        upi_id = payment_info.get("upi_id", "")
        pin = payment_info.get("pin", "")
        
        if not upi_id or "@" not in upi_id:
            return False
        if not pin or len(pin) < 4:
            return False
        
        # Simulate payment processing
        print(f"Processing PhonePe UPI payment of ₹{amount:.2f}")
        print(f"UPI ID: {upi_id}")
        return True
    
    def get_payment_method_name(self) -> str:
        return "PhonePe"


class PaytmPayment(PaymentStrategy):
    """Paytm UPI payment strategy"""
    
    def process_payment(self, amount: Decimal, payment_info: Dict[str, Any]) -> bool:
        """Process Paytm UPI payment"""
        upi_id = payment_info.get("upi_id", "")
        pin = payment_info.get("pin", "")
        
        if not upi_id or "@" not in upi_id:
            return False
        if not pin or len(pin) < 4:
            return False
        
        # Simulate payment processing
        print(f"Processing Paytm UPI payment of ₹{amount:.2f}")
        print(f"UPI ID: {upi_id}")
        return True
    
    def get_payment_method_name(self) -> str:
        return "Paytm"


class BHIMUPIPayment(PaymentStrategy):
    """BHIM UPI payment strategy"""
    
    def process_payment(self, amount: Decimal, payment_info: Dict[str, Any]) -> bool:
        """Process BHIM UPI payment"""
        upi_id = payment_info.get("upi_id", "")
        pin = payment_info.get("pin", "")
        
        if not upi_id or "@" not in upi_id:
            return False
        if not pin or len(pin) < 4:
            return False
        
        # Simulate payment processing
        print(f"Processing BHIM UPI payment of ₹{amount:.2f}")
        print(f"UPI ID: {upi_id}")
        return True
    
    def get_payment_method_name(self) -> str:
        return "BHIM UPI"


class PaymentProcessor:
    """Payment processor using Strategy pattern"""
    
    _strategies: Dict[str, PaymentStrategy] = {
        "credit_card": CreditCardPayment(),
        "paypal": PayPalPayment(),
        "bank_transfer": BankTransferPayment(),
        "google_pay": GooglePayPayment(),
        "phonepe": PhonePePayment(),
        "paytm": PaytmPayment(),
        "bhim_upi": BHIMUPIPayment()
    }
    
    @classmethod
    def process_payment(
        cls,
        method: str,
        amount: Decimal,
        payment_info: Dict[str, Any]
    ) -> bool:
        """Process payment using specified method"""
        strategy = cls._strategies.get(method.lower())
        if not strategy:
            raise ValueError(f"Unknown payment method: {method}")
        
        return strategy.process_payment(amount, payment_info)
    
    @classmethod
    def get_available_methods(cls) -> List[str]:
        """Get list of available payment methods"""
        return list(cls._strategies.keys())
    
    @classmethod
    def register_payment_method(cls, name: str, strategy: PaymentStrategy) -> None:
        """Register a new payment method"""
        cls._strategies[name.lower()] = strategy

