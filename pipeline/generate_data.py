import pandas as pd
import numpy as np
import os

np.random.seed(42)

counties = {
	'Dublin': 0.35, 'Cork': 0.15,
	'Galway': 0.08, 'Kildare': 0.07,
	'Meath': 0.06, 'Wicklow': 0.06,
	'Limerick': 0.06, 'Waterford': 0.05,
	'Wexford': 0.04, 'Kilkenny': 0.04,
	'Tipperary': 0.02, 'Clare': 0.02,
}

dublin_postcodes = [
	'Dublin 1', 'Dublin 2', 'Dublin 4',
	'Dublin 6', 'Dublin 7', 'Dublin 8',
	'Dublin 9', 'Dublin 12', 'Dublin 15',
	'Dublin 24'
]

postcode_multipliers = {
	'Dublin 2': 1.6, 'Dublin 4': 1.8,
	'Dublin 6': 1.5, 'Dublin 1': 1.2,
	'Dublin 7': 1.1, 'Dublin 8': 1.0,
	'Dublin 9': 1.0, 'Dublin 12': 0.9,
	'Dublin 15': 0.85, 'Dublin 24': 0.8,
}

n = 50000
dates = pd.date_range(start='2010-01-01',
					  end='2024-12-31', freq='D')
sampled_dates = np.random.choice(dates, n)

county_list = list(counties.keys())
county_weights = list(counties.values())
sampled_counties = np.random.choice(
	county_list, n, p=county_weights)

base_prices = {
	2010: 180000, 2011: 160000, 2012: 145000,
	2013: 140000, 2014: 155000, 2015: 175000,
	2016: 200000, 2017: 225000, 2018: 250000,
	2019: 265000, 2020: 270000, 2021: 295000,
	2022: 330000, 2023: 355000, 2024: 375000,
}

county_multipliers = {
	'Dublin': 1.6, 'Wicklow': 1.2,
	'Kildare': 1.15, 'Meath': 1.1,
	'Cork': 1.05, 'Galway': 1.0,
	'Limerick': 0.9, 'Waterford': 0.85,
	'Wexford': 0.82, 'Kilkenny': 0.82,
	'Tipperary': 0.75, 'Clare': 0.78,
}

prices = []
addresses = []

for i in range(n):
	county = sampled_counties[i]
	year = pd.Timestamp(sampled_dates[i]).year
	base = base_prices[year]
	multiplier = county_multipliers[county]
	noise = np.random.normal(1.0, 0.18)
	price = base * multiplier * noise
	price = max(60000, min(price, 3000000))
	prices.append(round(price, 2))

	if county == 'Dublin':
		postcode = np.random.choice(dublin_postcodes)
		mult = postcode_multipliers[postcode]
		prices[-1] = round(price * mult, 2)
		addresses.append(
			f"{np.random.randint(1,200)} Main St, "
			f"{postcode}")
	else:
		addresses.append(
			f"{np.random.randint(1,150)} "
			f"Church St, {county}")

desc = np.random.choice(
	['New Dwelling house/Apartment',
	 'Second-Hand Dwelling house/Apartment'],
	n, p=[0.25, 0.75])

dirty_indices = np.random.choice(n, 800, replace=False)
for idx in dirty_indices[:200]:
	prices[idx] = None
for idx in dirty_indices[200:400]:
	prices[idx] = -999
for idx in dirty_indices[400:600]:
	sampled_counties[idx] = None
for idx in dirty_indices[600:]:
	addresses[idx] = None

df = pd.DataFrame({
	'date': pd.to_datetime(sampled_dates)
				  .strftime('%d/%m/%Y'),
	'address': addresses,
	'county': sampled_counties,
	'eircode': ['D' + str(np.random.randint(
		10,99)) + ' XXXX' for _ in range(n)],
	'price': ['€{:,.2f}'.format(p)
			  if p is not None and p > 0
			  else p for p in prices],
	'not_full_market': np.random.choice(
		['Yes', 'No'], n, p=[0.05, 0.95]),
	'vat_exclusive': np.random.choice(
		['Yes', 'No'], n, p=[0.1, 0.9]),
	'desc': desc,
	'size': np.random.choice(
		['less than 38 sq metres',
		 '38 sq metres and above', ''],
		n, p=[0.1, 0.7, 0.2])
})

os.makedirs('data/raw', exist_ok=True)
df.to_csv('data/raw/PPR-ALL.csv', index=False)
print(f"✓ Generated {n} records")
print(f"✓ Nulls in price: "
	  f"{df['price'].isna().sum()}")
print(f"✓ Nulls in county: "
	  f"{df['county'].isna().sum()}")
print(f"✓ Saved to data/raw/PPR-ALL.csv")
print(df.head())

