import argparse

from app import create_app
from app.extensions import db
from app.models import Product
from app.services.data_generator import generate_data

parser=argparse.ArgumentParser(description="Reset and seed IOIP synthetic database")
parser.add_argument("--days",type=int,default=120)
parser.add_argument("--seed",type=int,default=42)
parser.add_argument("--reset",action="store_true",help="Drop existing demo tables before seeding")
args=parser.parse_args()
app=create_app()
with app.app_context():
    if args.reset:
        db.drop_all();db.create_all()
    elif Product.query.first():
        raise SystemExit("Database already contains data; use --reset to regenerate intentionally.")
    print(generate_data(args.days,args.seed))
