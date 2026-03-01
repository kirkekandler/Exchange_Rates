import requests
import zipfile
from io import BytesIO
from typing import List
import pandas as pd

URL_RATES_CURRENT: str = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref.zip"
URL_RATES_HISTORICAL: str = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"

FILENAME_RATES_CURRENT: str = "eurofxref.csv"
FILENAME_RATES_HISTORICAL: str = "eurofxref-hist.csv"

CURRENCIES: List[str] = ["USD", "SEK", "GBP", "JPY"]

FILENAME_HTML = "exchange_rates.html"

def download_zip(url: str) -> bytes:
    response: requests.Response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.content

def read_csv_from_zip(zip_bytes: bytes, filename: str) -> pd.DataFrame:
    with zipfile.ZipFile(BytesIO(zip_bytes)) as zip:
        with zip.open(filename) as file:
            data_frame: pd.DataFrame = pd.read_csv(file)
            data_frame.columns = data_frame.columns.str.strip()
            return data_frame
        
def get_current_rates(data_frame: pd.DataFrame, currencies: List[str]) -> List[float]:

    current_rates: List[float] = []

    for currency in currencies:
        value = data_frame[currency].iloc[0]
        value_as_float: float = float(value)
        current_rates.append(value_as_float)

    return current_rates

def get_historical_means(data_frame: pd.DataFrame, currencies: List[str]) -> List[float]:

    historical_means: List[float] = []

    for currency in currencies:
        mean_value = data_frame[currency].mean()
        mean_value_as_float: float = float(mean_value)
        historical_means.append(mean_value_as_float)

    return historical_means

def build_table_data_frame(
    currencies: List[str],
    current_rates: List[float],
    historical_means: List[float],
) -> pd.DataFrame:

    table_data: dict[str, List[float] | List[str]] = {
        "Currency Code": currencies,
        "Rate": current_rates,
        "Mean Historical Rate": historical_means,
    }

    table_data_frame: pd.DataFrame = pd.DataFrame(table_data)

    return table_data_frame

def main() -> None:

    current_rates_zip: bytes = download_zip(URL_RATES_CURRENT)
    historical_rates_zip: bytes = download_zip(URL_RATES_HISTORICAL)

    current_rates_data_frame: pd.DataFrame = read_csv_from_zip(current_rates_zip, FILENAME_RATES_CURRENT)
    historical_rates_data_frame: pd.DataFrame = read_csv_from_zip(historical_rates_zip, FILENAME_RATES_HISTORICAL)

    current_rates: List[float] = get_current_rates(current_rates_data_frame, CURRENCIES)
    historical_means: List[float] = get_historical_means(historical_rates_data_frame, CURRENCIES)

    table_data_frame: pd.DataFrame = build_table_data_frame(
        CURRENCIES,
        current_rates,
        historical_means,
    )

    table_data_frame.to_html(FILENAME_HTML, index=False)

if __name__ == "__main__":
    main()

