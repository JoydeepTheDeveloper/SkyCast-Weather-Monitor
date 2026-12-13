
import os
import queue
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import requests
import customtkinter as ctk
from PIL import Image


# ==========================================================
# CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent
ASSET_DIR = BASE_DIR / "assets" / "weather_icons"

API_KEY = "YOUR_API_KEY_HERE"

API_URL = "https://api.openweathermap.org/data/2.5/weather"

FONT = "JetBrains Mono"

WINDOW_SIZE = "850x650"
MIN_WIDTH = 700
MIN_HEIGHT = 520

REFRESH_INTERVAL = 5 * 60 * 1000  # 5 minutes

DEFAULT_CITIES = [
    "Kolkata",
    "Delhi",
    "Mumbai",
    "Chennai",
    "Bengaluru",
    "Srinagar",
    "Jaipur",
    "Lucknow"
]

MAX_WORKERS = 6


# ==========================================================
# CUSTOMTKINTER SETTINGS
# ==========================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# ==========================================================
# WEATHER ICON MANAGER
# ==========================================================

class WeatherIcons:

    def __init__(self):

        self.icons = {}

        icon_files = {
            "sunny_day": "sunny_day.png",
            "sunny_night": "sunny_night.png",

            "cloudy_day": "cloudy_day.png",
            "cloudy_night": "cloudy_night.png",

            "rainy_day": "rainy_day.png",
            "rainy_night": "rainy_night.png",

            "humid_day": "humid_day.png",
            "humid_night": "humid_night.png",

            "cool_day": "cool_day.png",
            "cool_night": "cool_night.png"
        }

        for key, filename in icon_files.items():

            image_path = ASSET_DIR / filename

            try:

                image = Image.open(image_path).convert("RGBA")

                self.icons[key] = ctk.CTkImage(
                    light_image=image,
                    dark_image=image,
                    size=(72, 72)
                )

            except FileNotFoundError:

                print(f"[WARNING] Icon not found: {image_path}")

            except Exception as error:

                print(f"[ERROR] Could not load {filename}: {error}")

    def get(self, key):

        return self.icons.get(key)


# ==========================================================
# WEATHER SERVICE
# ==========================================================

class WeatherService:

    def __init__(self):

        self.api_key = API_KEY

    def fetch_weather(self, city):

        city_key = city.casefold()

        if not self.api_key:

            return {
                "city": city,
                "city_key": city_key,
                "error": "API key missing. Configure your .env file."
            }

        try:

            params = {
                "q": city,
                "appid": self.api_key,
                "units": "metric"
            }

            response = requests.get(
                API_URL,
                params=params
            )

            response.raise_for_status()

            data = response.json()

            main = data["main"]
            weather = data["weather"][0]
            wind = data.get("wind", {})
            sys_data = data.get("sys", {})

            # Day/night detection using actual sunrise and sunset.
            current_time = data.get("dt")
            sunrise = sys_data.get("sunrise")
            sunset = sys_data.get("sunset")

            if (
                current_time is not None
                and sunrise is not None
                and sunset is not None
            ):

                is_day = sunrise <= current_time < sunset

            else:

                is_day = True

            condition = weather.get("main", "").lower()

            icon_key = self.get_icon_key(
                condition,
                is_day
            )

            # API wind speed is m/s.
            wind_speed = wind.get("speed", 0) * 3.6

            return {

                "city": data.get("name", city),

                "city_key": city_key,

                "country": sys_data.get("country", "--"),

                "temperature": round(main.get("temp", 0)),

                "feels_like": round(main.get("feels_like", 0)),

                "humidity": main.get("humidity", 0),

                "pressure": main.get("pressure", 0),

                "wind_speed": round(wind_speed, 1),

                "description": weather.get(
                    "description",
                    "Unknown"
                ).title(),

                "condition": condition,

                "icon_key": icon_key,

                "is_day": is_day,

                "visibility": round(
                    data.get("visibility", 0) / 1000,
                    1
                ),

                "updated_at": datetime.now().strftime("%H:%M:%S"),

                "error": None
            }

        except requests.exceptions.HTTPError:

            try:
                message = response.json().get(
                    "message",
                    "HTTP request failed"
                )

            except Exception:
                message = "HTTP request failed"

            return {
                "city": city,
                "city_key": city_key,
                "error": message.capitalize()
            }

        except requests.exceptions.Timeout:

            return {
                "city": city,
                "city_key": city_key,
                "error": "Request timed out."
            }

        except requests.exceptions.ConnectionError:

            return {
                "city": city,
                "city_key": city_key,
                "error": "Network connection failed."
            }

        except Exception as error:

            return {
                "city": city,
                "city_key": city_key,
                "error": str(error)
            }

    @staticmethod
    def get_icon_key(condition, is_day):

        if condition in (
            "thunderstorm",
            "rain",
            "drizzle"
        ):

            category = "rainy"

        elif condition == "clouds":

            category = "cloudy"

        elif condition == "clear":

            category = "sunny"

        elif condition in (
            "mist",
            "smoke",
            "haze",
            "dust",
            "fog",
            "sand",
            "ash",
            "squall",
            "tornado"
        ):

            category = "humid"

        elif condition == "snow":

            category = "cool"

        else:

            category = "cool"

        time_of_day = "day" if is_day else "night"

        return f"{category}_{time_of_day}"


# ==========================================================
# WEATHER CARD
# ==========================================================

class WeatherCard(ctk.CTkFrame):

    def __init__(
        self,
        master,
        city,
        icon_manager,
        remove_callback
    ):

        super().__init__(
            master,
            corner_radius=14,
            border_width=1,
            border_color="#343B4A",
            fg_color=("#F1F4F9", "#1B2230")
        )

        self.city = city
        self.icon_manager = icon_manager
        self.remove_callback = remove_callback

        self.grid_columnconfigure(0, weight=1)

        # HEADER
        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=14,
            pady=(10, 0)
        )

        header.grid_columnconfigure(0, weight=1)

        self.city_label = ctk.CTkLabel(
            header,
            text=city.upper(),
            font=(FONT, 14, "bold")
        )

        self.city_label.grid(
            row=0,
            column=0,
            sticky="w"
        )

        self.remove_button = ctk.CTkButton(
            header,
            text="×",
            width=28,
            height=25,
            corner_radius=7,
            font=(FONT, 15),
            fg_color="transparent",
            hover_color="#B83232",
            text_color=("gray20", "white"),
            command=lambda: self.remove_callback(self.city)
        )

        self.remove_button.grid(
            row=0,
            column=1,
            sticky="e"
        )

        # MAIN WEATHER SECTION
        main_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        main_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=14,
            pady=8
        )

        main_frame.grid_columnconfigure(1, weight=1)

        self.icon_label = ctk.CTkLabel(
            main_frame,
            text="--",
            font=(FONT, 12)
        )

        self.icon_label.grid(
            row=0,
            column=0,
            rowspan=2,
            padx=(0, 12)
        )

        self.temperature_label = ctk.CTkLabel(
            main_frame,
            text="--°C",
            font=(FONT, 29, "bold")
        )

        self.temperature_label.grid(
            row=0,
            column=1,
            sticky="w"
        )

        self.description_label = ctk.CTkLabel(
            main_frame,
            text="Waiting for data...",
            font=(FONT, 10),
            text_color="gray"
        )

        self.description_label.grid(
            row=1,
            column=1,
            sticky="w"
        )

        # WEATHER DETAILS
        details = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        details.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=14,
            pady=(0, 8)
        )

        details.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        self.feels_label = self.create_detail(
            details, "FEELS LIKE", "--°C", 0, 0
        )

        self.humidity_label = self.create_detail(
            details, "HUMIDITY", "--%", 0, 1
        )

        self.wind_label = self.create_detail(
            details, "WIND", "-- km/h", 1, 0
        )

        self.pressure_label = self.create_detail(
            details, "PRESSURE", "-- hPa", 1, 1
        )

        self.visibility_label = self.create_detail(
            details, "VISIBILITY", "-- km", 2, 0
        )

        self.country_label = self.create_detail(
            details, "COUNTRY", "--", 2, 1
        )

        # FOOTER
        self.updated_label = ctk.CTkLabel(
            self,
            text="Last updated: --",
            font=(FONT, 8),
            text_color="gray"
        )

        self.updated_label.grid(
            row=3,
            column=0,
            sticky="w",
            padx=14,
            pady=(0, 10)
        )

    def create_detail(
        self,
        parent,
        title,
        value,
        row,
        column
    ):

        frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        frame.grid(
            row=row,
            column=column,
            sticky="w",
            padx=(0, 5),
            pady=3
        )

        ctk.CTkLabel(
            frame,
            text=title,
            font=(FONT, 8),
            text_color="gray"
        ).pack(anchor="w")

        value_label = ctk.CTkLabel(
            frame,
            text=value,
            font=(FONT, 10, "bold")
        )

        value_label.pack(anchor="w")

        return value_label

    def show_weather(self, data):

        if data.get("error"):

            self.description_label.configure(
                text=f"ERROR: {data['error'][:35]}",
                text_color="#E05252"
            )

            self.updated_label.configure(
                text="Update failed"
            )

            return

        self.city_label.configure(
            text=f"{data['city'].upper()}, {data['country']}"
        )

        self.temperature_label.configure(
            text=f"{data['temperature']}°C"
        )

        self.description_label.configure(
            text=data["description"],
            text_color=("gray25", "#B8C5D9")
        )

        # PNG WEATHER ICON
        icon = self.icon_manager.get(
            data["icon_key"]
        )

        if icon:

            self.icon_label.configure(
                image=icon,
                text=""
            )

        else:

            self.icon_label.configure(
                image=None,
                text=data["icon_key"],
                font=(FONT, 9)
            )

        self.feels_label.configure(
            text=f"{data['feels_like']}°C"
        )

        self.humidity_label.configure(
            text=f"{data['humidity']}%"
        )

        self.wind_label.configure(
            text=f"{data['wind_speed']} km/h"
        )

        self.pressure_label.configure(
            text=f"{data['pressure']} hPa"
        )

        self.visibility_label.configure(
            text=f"{data['visibility']} km"
        )

        self.country_label.configure(
            text=data["country"]
        )

        self.updated_label.configure(
            text=f"Updated: {data['updated_at']}"
        )


# ==========================================================
# MAIN APPLICATION
# ==========================================================

class SkyCastApp(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("SkyCast | Weather Monitor")

        self.geometry(WINDOW_SIZE)

        self.minsize(
            MIN_WIDTH,
            MIN_HEIGHT
        )

        self.configure(
            fg_color=("#E8EDF5", "#111722")
        )

        self.weather_service = WeatherService()

        self.icon_manager = WeatherIcons()

        self.executor = ThreadPoolExecutor(
            max_workers=MAX_WORKERS
        )

        self.result_queue = queue.Queue()

        self.cards = {}

        self.city_names = []

        # Number of requests whose results are not yet processed.
        self.pending_requests = 0

        self.is_closing = False

        self.last_refresh = "--"

        self.build_interface()

        # Add default cities.
        for city in DEFAULT_CITIES:

            self.add_city(
                city,
                refresh=False
            )

        # Initial weather update.
        self.refresh_all()

        # Start queue processing.
        self.after(
            200,
            self.process_queue
        )

        # Automatic refresh.
        self.after(
            REFRESH_INTERVAL,
            self.automatic_refresh
        )

        self.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

    # ======================================================
    # BUILD GUI
    # ======================================================

    def build_interface(self):

        # HEADER
        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=22,
            pady=(16, 8)
        )

        title_frame = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )

        title_frame.pack(
            side="left"
        )

        ctk.CTkLabel(
            title_frame,
            text="SKYCAST",
            font=(FONT, 23, "bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame,
            text="REAL-TIME WEATHER MONITOR",
            font=(FONT, 9),
            text_color="gray"
        ).pack(anchor="w")

        self.status_label = ctk.CTkLabel(
            header,
            text="● CONNECTING",
            font=(FONT, 9, "bold"),
            text_color="#E0A83E"
        )

        self.status_label.pack(
            side="right",
            pady=8
        )

        # CONTROLS
        controls = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        controls.pack(
            fill="x",
            padx=22,
            pady=8
        )

        self.city_entry = ctk.CTkComboBox(
            controls,
            values=DEFAULT_CITIES,
            width=220,
            height=34,
            font=(FONT, 10),
            dropdown_font=(FONT, 10)
        )

        self.city_entry.pack(
            side="left",
            padx=(0, 8)
        )

        self.city_entry.set(
            "Enter or select a city"
        )

        self.add_button = ctk.CTkButton(
            controls,
            text="+ ADD",
            width=85,
            height=34,
            font=(FONT, 9, "bold"),
            command=self.add_city_from_entry
        )

        self.add_button.pack(
            side="left",
            padx=(0, 8)
        )

        self.refresh_button = ctk.CTkButton(
            controls,
            text="↻ REFRESH",
            width=105,
            height=34,
            font=(FONT, 9, "bold"),
            command=self.refresh_all
        )

        self.refresh_button.pack(
            side="left"
        )

        self.theme_menu = ctk.CTkOptionMenu(
            controls,
            values=["Dark", "Light", "System"],
            width=100,
            height=34,
            font=(FONT, 9),
            command=self.change_theme
        )

        self.theme_menu.pack(
            side="right"
        )

        self.theme_menu.set("Dark")

        # DASHBOARD INFORMATION
        info_frame = ctk.CTkFrame(
            self,
            corner_radius=10,
            fg_color=("#DCE4F0", "#1B2637")
        )

        info_frame.pack(
            fill="x",
            padx=22,
            pady=(4, 10)
        )

        self.city_count_label = ctk.CTkLabel(
            info_frame,
            text="MONITORED CITIES: 0",
            font=(FONT, 9, "bold")
        )

        self.city_count_label.pack(
            side="left",
            padx=14,
            pady=10
        )

        self.refresh_time_label = ctk.CTkLabel(
            info_frame,
            text="LAST REFRESH: --",
            font=(FONT, 9),
            text_color="gray"
        )

        self.refresh_time_label.pack(
            side="right",
            padx=14
        )

        # WEATHER DASHBOARD
        self.dashboard = ctk.CTkScrollableFrame(
            self,
            corner_radius=12,
            fg_color="transparent"
        )

        self.dashboard.pack(
            fill="both",
            expand=True,
            padx=16,
            pady=(0, 10)
        )

        self.dashboard.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        # FOOTER
        footer = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        footer.pack(
            fill="x",
            padx=22,
            pady=(0, 10)
        )

        ctk.CTkLabel(
            footer,
            text="POWERED BY OPENWEATHERMAP API",
            font=(FONT, 8),
            text_color="gray"
        ).pack(side="left")

        ctk.CTkLabel(
            footer,
            text="SKYCAST WEATHER MONITOR",
            font=(FONT, 8),
            text_color="gray"
        ).pack(side="right")

    # ======================================================
    # ADD CITY
    # ======================================================

    def add_city_from_entry(self):

        city = self.city_entry.get().strip()

        if not city or city == "Enter or select a city":

            self.status_label.configure(
                text="● ENTER A CITY",
                text_color="#E0A83E"
            )

            return

        self.add_city(city)

        self.city_entry.set("")

    def add_city(self, city, refresh=True):

        city = city.strip()

        if not city:
            return

        city_key = city.casefold()

        if city_key in self.city_names:

            self.status_label.configure(
                text="● CITY ALREADY ADDED",
                text_color="#E0A83E"
            )

            return

        self.city_names.append(city_key)

        card = WeatherCard(
            self.dashboard,
            city,
            self.icon_manager,
            self.remove_city
        )

        self.cards[city_key] = card

        self.update_card_layout()

        self.update_city_count()

        if refresh:

            self.fetch_city(city)

    # ======================================================
    # REMOVE CITY
    # ======================================================

    def remove_city(self, city):

        city_key = city.casefold()

        card = self.cards.pop(
            city_key,
            None
        )

        if card:

            card.destroy()

        if city_key in self.city_names:

            self.city_names.remove(city_key)

        self.update_card_layout()

        self.update_city_count()

    # ======================================================
    # CARD LAYOUT
    # ======================================================

    def update_card_layout(self):

        for index, city_key in enumerate(self.city_names):

            card = self.cards.get(city_key)

            if card:

                card.grid(
                    row=index // 2,
                    column=index % 2,
                    sticky="nsew",
                    padx=6,
                    pady=6
                )

    def update_city_count(self):

        self.city_count_label.configure(
            text=f"MONITORED CITIES: {len(self.city_names)}"
        )

    # ======================================================
    # FETCH CITY
    # ======================================================

    def fetch_city(self, city):

        if self.is_closing:
            return

        self.pending_requests += 1

        self.executor.submit(
            self.weather_worker,
            city
        )

        self.update_refresh_status()

    def weather_worker(self, city):

        try:

            result = self.weather_service.fetch_weather(city)

        except Exception as error:

            result = {
                "city": city,
                "city_key": city.casefold(),
                "error": str(error)
            }

        # Worker threads communicate with the GUI
        # through the queue. They never modify widgets.
        self.result_queue.put(result)

    # ======================================================
    # REFRESH ALL CITIES
    # ======================================================

    def refresh_all(self):

        if self.is_closing:
            return

        if not self.city_names:

            self.status_label.configure(
                text="● NO CITIES",
                text_color="#E0A83E"
            )

            return

        self.refresh_button.configure(
            state="disabled",
            text="LOADING..."
        )

        self.status_label.configure(
            text="● UPDATING",
            text_color="#E0A83E"
        )

        for city_key in list(self.city_names):

            card = self.cards.get(city_key)

            if card:

                card.description_label.configure(
                    text="Fetching weather...",
                    text_color="gray"
                )

                self.fetch_city(card.city)

    # ======================================================
    # REFRESH STATUS
    # ======================================================

    def update_refresh_status(self):

        if self.pending_requests > 0:

            self.refresh_button.configure(
                state="disabled",
                text=f"LOADING ({self.pending_requests})"
            )

            self.status_label.configure(
                text="● UPDATING",
                text_color="#E0A83E"
            )

        else:

            self.refresh_button.configure(
                state="normal",
                text="↻ REFRESH"
            )

            self.status_label.configure(
                text="● SYSTEM READY",
                text_color="#35B879"
            )

    # ======================================================
    # PROCESS BACKGROUND RESULTS
    # ======================================================

    def process_queue(self):

        if self.is_closing:
            return

        received_results = 0

        while True:

            try:

                result = self.result_queue.get_nowait()

            except queue.Empty:

                break

            received_results += 1

            city_key = result.get("city_key", "").casefold()

            card = self.cards.get(city_key)

            if card:

                card.show_weather(result)

        # Every completed worker places exactly one result
        # in the queue, including failed requests.
        self.pending_requests -= received_results

        self.pending_requests = max(
            0,
            self.pending_requests
        )

        if received_results:

            self.last_refresh = datetime.now().strftime(
                "%H:%M:%S"
            )

            self.refresh_time_label.configure(
                text=f"LAST REFRESH: {self.last_refresh}"
            )

        self.update_refresh_status()

        if not self.is_closing:

            self.after(
                200,
                self.process_queue
            )

    # ======================================================
    # AUTOMATIC REFRESH
    # ======================================================

    def automatic_refresh(self):

        if self.is_closing:
            return

        self.refresh_all()

        self.after(
            REFRESH_INTERVAL,
            self.automatic_refresh
        )

    # ======================================================
    # THEME
    # ======================================================

    def change_theme(self, theme):

        ctk.set_appearance_mode(
            theme.lower()
        )

    # ======================================================
    # CLOSE APPLICATION
    # ======================================================

    def close_application(self):

        self.is_closing = True

        self.executor.shutdown(
            wait=False,
            cancel_futures=True
        )

        self.destroy()


# ==========================================================
# APPLICATION ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    app = SkyCastApp()

    app.mainloop()
