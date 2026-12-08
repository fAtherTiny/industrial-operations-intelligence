
import sys
from pathlib import Path

# Make the project root importable when this script is run directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import create_app
from app.models import Asset, Product, ProductionRecord


def main():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "SYNTHETIC_DAYS": 90,
        "SYNTHETIC_SEED": 42,
        "ENERGY_TARIFF_PER_KWH": 0.14,
    })

    with app.app_context():
        counts = {
            "products": Product.query.count(),
            "assets": Asset.query.count(),
            "production_records": ProductionRecord.query.count(),
        }
        print(counts)

        assert counts["products"] == 3, "Expected 3 synthetic products."
        assert counts["assets"] == 9, "Expected 9 synthetic assets."
        assert counts["production_records"] >= 810, (
            "Expected at least 810 production records."
        )

    print("IOIP smoke verification passed.")


if __name__ == "__main__":
    main()
