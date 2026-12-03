"""tests.py - automated unit tests for the farm cooperative ledger."""
import os
import tempfile
import security
import storage
from models import Cooperative, Farmer


def test_delivery_and_payment_flow():
    farmer = Farmer("jean mukasa", "712345678")
    earned = farmer.record_delivery(25, 4000)
    assert earned == 100000
    assert farmer.total_kg() == 25
    assert farmer.balance_due == 100000

    farmer.record_payment(60000)
    assert farmer.total_paid() == 60000
    assert farmer.balance_due == 40000


def test_overpayment_and_negative_values_rejected():
    farmer = Farmer("Aline", "798765432")
    farmer.record_delivery(10, 2000)  # due = 20000

    for bad_kg, bad_price in [(0, 2000), (-5, 2000), (10, 0), (10, -100)]:
        try:
            farmer.record_delivery(bad_kg, bad_price)
            raise AssertionError("Invalid delivery accepted")
        except ValueError:
            pass

    for bad_pay in [0, -1000, 20001]:
        try:
            farmer.record_payment(bad_pay)
            raise AssertionError("Invalid payment accepted")
        except ValueError:
            pass


def test_invalid_phone_and_duplicate_farmer():
    coop = Cooperative("Rwenzori Tea", "Tea")
    f1 = Farmer("Grace", "711223344")
    coop.add_farmer(f1)

    for bad_phone in ["12345", "71122334A", "", "1234567890"]:
        try:
            Farmer("Test", bad_phone)
            raise AssertionError(f"Invalid phone {bad_phone!r} accepted")
        except ValueError:
            pass

    try:
        coop.add_farmer(Farmer("Duplicate", "711223344"))
        raise AssertionError("Duplicate farmer phone accepted")
    except ValueError:
        pass


def test_json_persistence():
    coop = Cooperative("Gitega Coffee", "Coffee")
    f = Farmer("Eric", "722334455")
    f.record_delivery(15.5, 3000)
    f.record_payment(20000)
    coop.add_farmer(f)

    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "test_coop.json")
        storage.save(coop, path)
        loaded = storage.load(path)
        assert loaded.name == "Gitega Coffee"
        assert "722334455" in loaded.farmers
        loaded_farmer = loaded.find("722334455")
        assert loaded_farmer.total_kg() == 15.5
        assert loaded_farmer.balance_due == 26500.0


def test_password_hash_and_verification():
    with tempfile.TemporaryDirectory() as tmpdir:
        orig_admin = security.ADMIN_FILE
        security.ADMIN_FILE = os.path.join(tmpdir, "admin.json")
        try:
            assert security.check_password("anything") is False
            security.set_admin_password("CoopSecure2026!")
            assert security.check_password("CoopSecure2026!") is True
            assert security.check_password("WrongPass") is False
        finally:
            security.ADMIN_FILE = orig_admin


if __name__ == "__main__":
    all_tests = [
        test_delivery_and_payment_flow,
        test_overpayment_and_negative_values_rejected,
        test_invalid_phone_and_duplicate_farmer,
        test_json_persistence,
        test_password_hash_and_verification,
    ]
    for t in all_tests:
        t()
        print("PASSED:", t.__name__)
