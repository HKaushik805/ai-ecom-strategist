import pandas as pd
import random
from datetime import datetime, timedelta

def generate_data():
    products = ['Silk Scarf', 'Leather Belt', 'Cotton T-Shirt', 'Wool Cap', 'Canvas Bag']
    data = []
    for i in range(100):
        date = datetime.now() - timedelta(days=random.randint(0, 90))
        product = random.choice(products)
        quantity = random.randint(1, 3)
        price = random.choice([25, 50, 75, 100])
        customer = f"Customer_{random.randint(1, 20)}" # High repeat customers for testing CLV
        data.append([date, customer, product, quantity, price, quantity * price])

    df = pd.DataFrame(data, columns=['Date', 'Customer_ID', 'Product', 'Quantity', 'Unit_Price', 'Total_Sales'])
    df.to_csv('sample_shopify_data.csv', index=False)
    print("Success: sample_shopify_data.csv created.")

if __name__ == "__main__":
    generate_data()