"""models.py - data classes and business rules for the farm cooperative ledger."""


class Farmer:
    def __init__(self, name, phone):
        if not name or not name.strip():
            raise ValueError("Farmer name is required")
        phone_str = str(phone).strip()
        if not (phone_str.isdigit() and len(phone_str) == 9):
            raise ValueError("Phone number must have exactly 9 digits")
        self.name = name.strip().title()
        self.phone = phone_str
        self.deliveries = []      # list of {"kg": float/int, "price_per_kg": int/float, "amount": float}
        self.balance_due = 0.0    # unpaid amount owed to the farmer

    def record_delivery(self, kg, price_per_kg):
        if kg <= 0:
            raise ValueError("Delivery weight (kg) must be positive")
        if price_per_kg <= 0:
            raise ValueError("Price per kg must be positive")
        amount = round(kg * price_per_kg, 2)
        self.deliveries.append({
            "kg": kg,
            "price_per_kg": price_per_kg,
            "amount": amount,
        })
        self.balance_due = round(self.balance_due + amount, 2)
        return amount

    def record_payment(self, amount):
        if amount <= 0:
            raise ValueError("Payment amount must be positive")
        if round(amount, 2) > self.balance_due:
            raise ValueError("Payment exceeds unpaid balance")
        self.balance_due = round(self.balance_due - amount, 2)

    def total_kg(self):
        return round(sum(d["kg"] for d in self.deliveries), 2)

    def total_earned(self):
        return round(sum(d["amount"] for d in self.deliveries), 2)

    def total_paid(self):
        return round(self.total_earned() - self.balance_due, 2)

    def to_dict(self):
        return {
            "name": self.name,
            "phone": self.phone,
            "deliveries": self.deliveries,
            "balance_due": self.balance_due,
        }

    @classmethod
    def from_dict(cls, data):
        farmer = cls(data["name"], data["phone"])
        farmer.deliveries = list(data.get("deliveries", []))
        farmer.balance_due = round(float(data.get("balance_due", 0.0)), 2)
        return farmer

    def __str__(self):
        return (
            f"{self.name:<20}{self.phone:<11}"
            f"{self.total_kg():>8.1f}{self.total_earned():>12,.0f}"
            f"{self.total_paid():>12,.0f}{self.balance_due:>12,.0f}"
        )


class Cooperative:
    def __init__(self, name, crop="Coffee"):
        if not name or not name.strip():
            raise ValueError("Cooperative name is required")
        self.name = name.strip()
        self.crop = crop.strip().title()
        self.farmers = {}  # phone -> Farmer

    def add_farmer(self, farmer):
        if farmer.phone in self.farmers:
            raise ValueError("A farmer with this phone number already exists")
        self.farmers[farmer.phone] = farmer

    def find(self, phone):
        phone_str = str(phone).strip()
        try:
            return self.farmers[phone_str]
        except KeyError:
            raise ValueError(f"No farmer found with phone {phone_str}")

    def total_kg(self):
        return round(sum(f.total_kg() for f in self.farmers.values()), 2)

    def total_earned(self):
        return round(sum(f.total_earned() for f in self.farmers.values()), 2)

    def total_paid(self):
        return round(sum(f.total_paid() for f in self.farmers.values()), 2)

    def total_balance_due(self):
        return round(sum(f.balance_due for f in self.farmers.values()), 2)
