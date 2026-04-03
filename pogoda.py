import requests
from datetime import datetime, timedelta
import json
import os


class WeatherForecast:
    def __init__(self, latitude, longitude, result_file="wyniki.json"):
        self.latitude = latitude
        self.longitude = longitude
        self.result_file = result_file
        self._cache = self._load_cache()

    def _load_cache(self):
        """Ładuje dane z pliku JSON."""
        if not os.path.exists(self.result_file):
            return {}

        try:
            with open(self.result_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            print("Błąd: uszkodzony plik cache — tworzę nowy.")
            return {}
        except Exception as e:
            print(f"Błąd podczas wczytywania cache: {e}")
            return {}

    def _save_cache(self):
        """Zapisuje cały cache do pliku JSON."""
        try:
            with open(self.result_file, "w", encoding="utf-8") as f:
                json.dump(self._cache, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Błąd zapisu cache: {e}")

    def _fetch_from_api(self, date):
        """Pobiera dane pogodowe z API."""
        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={self.latitude}"
            f"&longitude={self.longitude}"
            "&daily=rain_sum"
            "&timezone=Europe%2FLondon"
            f"&start_date={date}"
            f"&end_date={date}"
        )

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()
            rain_sum = data.get("daily", {}).get("rain_sum", [None])[0]

            if rain_sum is None:
                return "Nie wiem"
            elif rain_sum > 0.0:
                return "Będzie padać"
            elif rain_sum == 0.0:
                return "Nie będzie padać"

        except requests.exceptions.Timeout:
            print("Błąd: Przekroczono czas oczekiwania na API")
        except requests.exceptions.ConnectionError:
            print("Błąd: Problem z połączeniem z API (brak internetu?)")
        except requests.exceptions.HTTPError as e:
            print(f"Błąd HTTP: {e}")
        except (KeyError, IndexError, TypeError):
            print("Błąd: Nieoczekiwany format danych z API")
        except Exception as e:
            print(f"Nieznany błąd: {e}")

        return "Nie wiem"

    def __getitem__(self, date):
        """Zwraca prognozę pogody dla podanej daty."""
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise KeyError(f"Nieprawidłowy format daty: {date}")

        if date in self._cache:
            return self._cache[date]

        result = self._fetch_from_api(date)
        self._cache[date] = result
        self._save_cache()
        return result

    def __setitem__(self, date, value):
        """Ustawia ręcznie prognozę."""
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise KeyError(f"Nieprawidłowy format daty: {date}")

        allowed_values = {"Będzie padać", "Nie będzie padać", "Nie wiem"}
        if value not in allowed_values:
            raise ValueError(f"Nieprawidłowa wartość. Dozwolone: {allowed_values}")

        self._cache[date] = value
        self._save_cache()

    def __iter__(self):
        return iter(self._cache.keys())

    def items(self):
        for date, result in self._cache.items():
            yield date, result


def get_searched_date():
    """Pobiera poprawną datę od użytkownika."""
    while True:
        user_input = input("Podaj datę (YYYY-MM-DD) lub Enter = jutro: ").strip()

        if user_input == "":
            return (datetime.today() + timedelta(days=1)).strftime("%Y-%m-%d")

        try:
            datetime.strptime(user_input, "%Y-%m-%d")
            return user_input
        except ValueError:
            print("❌ Nieprawidłowy format daty. Spróbuj ponownie.")


def main():
    weather_forecast = WeatherForecast(
        latitude=50.054167,
        longitude=19.935278,
        result_file="wyniki.json"
    )

    try:
        date = get_searched_date()
        result = weather_forecast[date]

        print(f"\n📅 Prognoza dla {date}: {result}")

        print("\n📌 Zapisane daty:")
        for d in weather_forecast:
            print(f"  - {d}")

        print("\n📊 Wszystkie dane:")
        for d, r in weather_forecast.items():
            print(f"  {d}: {r}")

    except KeyError as e:
        print(f"Błąd: {e}")
    except Exception as e:
        print(f"Nieoczekiwany błąd programu: {e}")


if __name__ == "__main__":
    main()