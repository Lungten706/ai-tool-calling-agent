"""Tools the AI agent is allowed to call."""
import csv
from pathlib import Path
from difflib import get_close_matches

PRODUCT_FILE = Path(__file__).with_name("products.csv")


def get_product_price(product_name: str) -> dict:
    """Look up a product in the local CSV file and return its details."""
    if not product_name or not product_name.strip():
        return {"found": False, "message": "No product name was provided."}

    with PRODUCT_FILE.open("r", newline="", encoding="utf-8") as csvfile:
        products = list(csv.DictReader(csvfile))

    requested = product_name.strip().casefold()

    for product in products:
        if product["product_name"].casefold() == requested:
            return {"found": True, **product}

    names = [p["product_name"] for p in products]
    suggestions = get_close_matches(product_name, names, n=3, cutoff=0.45)
    return {
        "found": False,
        "message": f"No exact match for '{product_name}'.",
        "suggestions": suggestions,
    }
