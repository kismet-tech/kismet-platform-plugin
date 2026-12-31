"""Compare signed-out page and guest tool receipts for one stay. No network or credentials."""
import json
from datetime import date
from pathlib import Path
import sys


def dated_map_failures(page):
    """Compare visible prices after the UI's rounding, not raw nightly rent."""
    card = page.get("card_nightly_minor")
    pin = page.get("pin_nightly_minor")
    if page.get("pin_unpriced") is True:
        return [] if pin is None else ["conflicting map price evidence"]
    if type(card) is not int or type(pin) is not int or min(card, pin) < 0:
        return ["missing dated price evidence"]
    if page.get("pin_basis") != "dated" or card != pin:
        return ["dated map price"]
    return []


def check(evidence):
    expected = evidence["expected"]
    keys = ("home", "arrival", "departure", "guests", "currency", "total_minor")
    if (not isinstance(expected["home"], str) or not expected["home"].strip()
            or date.fromisoformat(expected["arrival"]) >= date.fromisoformat(expected["departure"])
            or type(expected["guests"]) is not int or expected["guests"] < 1
            or type(expected["total_minor"]) is not int or expected["total_minor"] < 0
            or not isinstance(expected["currency"], str) or len(expected["currency"]) != 3):
        raise ValueError("Incomplete or invalid reference stay")
    result = {}
    for surface, required in (("page", ("detail", "search", "map")),
                              ("agent", ("search", "detail", "quote"))):
        obs = evidence.get(surface)
        if not obs:
            result[surface] = ["missing evidence"]
            continue
        failures = [key for key in keys if type(obs.get(key)) is not type(expected[key])
                    or obs.get(key) != expected[key]]
        failures.extend(key for key in required if obs.get("checks", {}).get(key) is not True)
        if surface == "page" and obs.get("checks", {}).get("map") is True:
            failures.extend(dated_map_failures(obs))
        if obs.get("error") or obs.get("signed_out") is not True:
            failures.append("error or unverified public access")
        result[surface] = failures
    return result


if __name__ == "__main__":
    results = check(json.loads(Path(sys.argv[1]).read_text()))
    print(json.dumps(results, indent=2))
    sys.exit(int(any(results.values())))
