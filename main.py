"""main.py - interactive menu for the farm cooperative ledger."""
import security
import storage
from models import Farmer

DATA_FILE = "cooperative.json"


def ask_positive_float(prompt, label="Value"):
    raw = input(prompt).strip().replace(",", ".")
    try:
        value = float(raw)
    except ValueError:
        raise ValueError(f"{label} must be a valid number")
    if value <= 0:
        raise ValueError(f"{label} must be positive")
    return value


def login():
    for _ in range(3):
        pwd = input("Administrator password: ")
        if security.check_password(pwd):
            security.log_event("login success")
            return True
        print("Access denied")
        security.log_event("login failure", level="WARNING")
    print("Too many failed attempts")
    security.log_event("account session blocked after 3 failed logins", level="WARNING")
    return False


def show_season_report(coop):
    print(f"\n=== Season Report: {coop.name} ({coop.crop}) ===")
    print(
        f"{'Farmer':<20}{'Phone':<11}"
        f"{'Kg':>8}{'Earned':>12}{'Paid':>12}{'Due':>12}"
    )
    print("-" * 75)
    for farmer in coop.farmers.values():
        print(farmer)
    print("-" * 75)
    print(
        f"Totals -> Weight: {coop.total_kg():,.1f} kg | "
        f"Earned: {coop.total_earned():,.0f} | "
        f"Paid: {coop.total_paid():,.0f} | "
        f"Balance Due: {coop.total_balance_due():,.0f}"
    )


def main():
    if not login():
        return

    coop = storage.load(DATA_FILE)
    while True:
        print(
            "\n1 Register farmer | 2 Record delivery | 3 Record payment | "
            "4 Season report | 0 Exit"
        )
        choice = input("Choice: ").strip()
        if choice == "0":
            storage.save(coop, DATA_FILE)
            security.log_event("session closed")
            break
        try:
            if choice == "1":
                name = input("Farmer name: ")
                phone = input("Phone (9 digits): ")
                coop.add_farmer(Farmer(name, phone))
                security.log_event(f"farmer registered ({phone.strip()})")
            elif choice == "2":
                phone = input("Farmer phone: ")
                farmer = coop.find(phone)
                kg = ask_positive_float("Quantity (kg): ", "Quantity")
                price = ask_positive_float("Price per kg: ", "Price per kg")
                amount = farmer.record_delivery(kg, price)
                security.log_event(
                    f"delivery recorded for {farmer.phone}: {kg} kg @ {price} = {amount}"
                )
            elif choice == "3":
                phone = input("Farmer phone: ")
                farmer = coop.find(phone)
                amount = ask_positive_float("Payment amount: ", "Payment amount")
                farmer.record_payment(amount)
                security.log_event(
                    f"payment recorded for {farmer.phone}: {amount}"
                )
            elif choice == "4":
                show_season_report(coop)
                security.log_event("season report viewed")
            else:
                print("Unknown option")
        except ValueError as err:
            print("Error:", err)
            security.log_event(f"rejected: {err}", level="WARNING")

        storage.save(coop, DATA_FILE)

    print("Goodbye")


if __name__ == "__main__":
    main()
