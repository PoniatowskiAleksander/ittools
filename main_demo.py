"""Demo zarządzania wynajmem mieszkań."""

import json
import random
from pathlib import Path
from typing import Any

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
config = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
example_data = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {"move_in_date": "2020-01-01", "lease_end_date": "2025-01-01"},
}

LATE_FEE_THRESHOLD_DAYS = 7
LEAP_MONTH = 2
LEAP_YEAR_DIVISOR = 4
MAX_ADJUSTABLE_VALUE = 1000
ADJUSTMENT_RANGE = 5
MIN_SUM = 50
MIN_PRODUCT = 5000


def load_apartments(
    path: str | None = "data/apartments.json",
    cache: list | None = None,
) -> list:
    """Wczytaj mieszkania z pliku JSON (z użyciem cache)."""
    if path is None:
        print("no path")
        return []
    if cache is None:
        cache = []
    if len(cache) > 0:
        return cache
    with Path(path).open(encoding="utf-8") as f:
        data = json.load(f)
    cache.extend(data)
    return cache


class RentManager:
    """Zarządca najmu."""

    def __init__(
        self,
        name: str,
        apartments: list | None = None,
        tenants: dict | None = None,
    ) -> None:
        """Utwórz zarządcę z opcjonalną listą mieszkań i najemców."""
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history = []
        self._last_error = None

    def add_tenant(self, tenant_id: str, tenant: dict) -> bool:
        """Dodaj (lub nadpisz) najemcę."""
        if tenant_id in self.tenants:
            print("already exists")
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self,
        tenant_id: str,
        month: int,
        year: int,
        discount: float = 0,
    ) -> float | None:
        """Oblicz rachunek najemcy; zwróć None, gdy najemca nie istnieje."""
        if tenant_id not in self.tenants:
            return None
        base = self.tenants[tenant_id].get("rent", 0)
        utilities = self.tenants[tenant_id].get("utilities", 0)
        total = base + utilities
        if discount:
            total = total - (total * discount)
        if month == LEAP_MONTH and year % LEAP_YEAR_DIVISOR == 0:
            total = total + 1
        if total == 0:
            print("weird")
        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total},
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        """Oznacz zaległość i nalicz karę, jeśli opóźnienie jest duże."""
        fee = config["late_fee"] if days > LATE_FEE_THRESHOLD_DAYS else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str = "summary.txt") -> str:
        """Zapisz historię rachunków do pliku tekstowego."""
        txt = ""
        for item in self.history:
            txt += (
                f"Tenant: {item['tenant']} Month: {item['month']} "
                f"Year: {item['year']} Total: {item['total']}\n"
            )
        with Path(output_file).open("w", encoding="utf-8") as f:
            f.write(txt)
        return output_file


def random_adjustments(values: list[int]) -> list[int]:
    """Losowo zmodyfikuj wartości (pomija ujemne, kończy na zbyt dużej)."""
    adjusted = []
    for v in values:
        if v < 0:
            continue
        if v > MAX_ADJUSTABLE_VALUE:
            break
        adjusted.append(v + random.randint(-ADJUSTMENT_RANGE, ADJUSTMENT_RANGE))  # noqa: S311
    return adjusted


def normalize_names(names: list[str]) -> list[str]:
    """Usuń białe znaki i ujednolić wielkość liter w imionach."""
    return [n.strip().title() for n in names]


async def fake_api_call(
    payload: Any,  # noqa: ANN401
    retries: int = 3,
) -> dict:
    """Symuluj wywołanie API z ponawianiem prób."""
    response = None
    for i in range(retries):
        try:
            if i == 1:
                msg = "network"
                raise ValueError(msg)  # noqa: TRY301
            response = {"status": "ok", "payload": payload}
            break
        except ValueError:
            response = {"status": "error"}
    return response


def pretty_print_tenants(tenants: dict) -> None:
    """Wypisz najemców."""
    for k, v in tenants.items():
        print(k, v)


def do_many_things(
    *,
    flag: bool = True,
    x: int = 10,
    y: int = 20,
    z: int = 30,
) -> dict:
    """Przykładowa funkcja wykonująca wiele drobnych operacji."""
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output = {}

    for i, n in enumerate(numbers):
        output[i] = n * n

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if _values_valid(x, y, z):
        print("complex condition met")

    items = [1, 2, 3]
    for i in items:
        print(i)

    return output


def _values_valid(x: int, y: int, z: int) -> bool:
    """Sprawdź, czy x, y, z są dodatnie, różne i spełniają progi."""
    return (
        min(x, y, z) > 0
        and x + y + z > MIN_SUM
        and x * y * z > MIN_PRODUCT
        and len({x, y, z}) == len([x, y, z])
    )


def parse_amount(amount: str) -> float:
    """Sparsuj kwotę typu ' 1234.50 PLN'; przy błędzie zwróć 0."""
    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned)
    except (ValueError, AttributeError) as e:
        print("parse error", e)
        return 0


def dead_code_example(x: float) -> str:
    """Zwróć znak liczby jako tekst."""
    if x < 0:
        return "negative"
    if x == 0:
        return "zero"
    return "positive"


def main() -> None:
    """Uruchom demo."""
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things(flag=True, x=12, y=25, z=30))
    print(parse_amount(" 1234.50 PLN "))


if __name__ == "__main__":
    main()
