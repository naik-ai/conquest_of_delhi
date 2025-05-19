import pandas as pd
import requests
from bs4 import BeautifulSoup
from pathlib import Path


def fetch_indian_cities_data():
    """Fetch Indian cities GDP data from Wikipedia."""
    url = "https://en.wikipedia.org/wiki/List_of_Indian_metropolitan_areas_by_GDP"
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    # Find the table with GDP data
    table = soup.find("table", {"class": "wikitable"})

    # Extract data
    data = []
    rows = table.find_all("tr")[1:]  # Skip header row

    for row in rows:
        cols = row.find_all("td")
        if len(cols) >= 5:  # Ensure we have enough columns
            city = cols[1].text.strip()
            gdp = cols[3].text.strip()
            # Clean GDP value (remove ₹ and convert to float)
            gdp = float(gdp.replace("₹", "").replace(",", "").split()[0])
            contribution = float(cols[5].text.strip())
            data.append({"city": city, "gdp": gdp, "contribution": contribution})

    return pd.DataFrame(data)


def clean_data(df):
    """Clean the data by removing annotations and ensuring correct data types."""
    # Remove footnote markers like [a], [b] from city names
    df["city"] = df["city"].str.replace(r"\[\w+\]", "", regex=True)

    # Ensure gdp and contribution are correct data types
    df["gdp"] = pd.to_numeric(df["gdp"], errors="coerce")
    df["contribution"] = pd.to_numeric(df["contribution"], errors="coerce")

    # Drop any rows with missing values
    df = df.dropna()

    return df


def process_and_save_data():
    """Process the data and save to CSV."""
    # Create data directory if it doesn't exist
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)

    # Fetch and process data
    df = fetch_indian_cities_data()

    # Clean the data
    df = clean_data(df)

    # Sort by GDP contribution
    df = df.sort_values("contribution", ascending=False)

    # Save to CSV
    output_path = data_dir / "cities.csv"
    df.to_csv(output_path, index=False)
    print(f"Data saved to {output_path}")

    return df


if __name__ == "__main__":
    process_and_save_data()
