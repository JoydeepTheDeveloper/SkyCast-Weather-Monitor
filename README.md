# 🌤️ SkyCast – Weather Monitor

**A real-time multi-city weather monitoring desktop application built with Python, CustomTkinter, and OpenWeatherMap API.**

SkyCast provides live weather information for multiple cities through a clean, compact dashboard. It uses background threading to fetch weather data without freezing the GUI and displays weather conditions using custom PNG icons.

---

## 📸 Application Outputs

Click below to view the application screenshots:

- [View Main Dashboard](outputs/dashboard.png)
- [View Multi-City Weather Dashboard](outputs/multiple_cities.png)
- [View Light Mode](outputs/light_mode.png)
- [View Dark Mode](outputs/dark_mode.png)

---

## ✨ Features

- **Real-Time Weather:** Fetches current weather information using OpenWeatherMap API.
- **Multi-City Monitoring:** Monitor multiple cities simultaneously.
- **Background Threading:** Uses `ThreadPoolExecutor` to prevent API requests from freezing the GUI.
- **Custom Weather Icons:** Displays PNG icons for sunny, cloudy, rainy, humid, and cool conditions.
- **Day/Night Detection:** Determines day and night using sunrise and sunset timestamps.
- **Automatic Refresh:** Updates weather information every 5 minutes.
- **Manual Refresh:** Refresh weather information whenever required.
- **Dynamic City Management:** Add or remove cities from the dashboard.
- **Theme Selection:** Supports Dark, Light, and System appearance modes.
- **Weather Information:** Displays temperature, feels-like temperature, humidity, wind speed, pressure, and visibility.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| CustomTkinter | Modern desktop GUI |
| Requests | API communication |
| Pillow (PIL) | PNG image processing |
| Python-dotenv | Environment variable management |
| ThreadPoolExecutor | Background API requests |
| OpenWeatherMap API | Live weather data |

---

## 📁 Project Structure

```text
SkyCast-Weather-Monitor/
│
├── weather.py
├── requirements.txt
├── .env
├── .gitignore
│
├── assets/
│   └── weather_icons/
│       ├── sunny_day.png
│       ├── sunny_night.png
│       ├── cloudy_day.png
│       ├── cloudy_night.png
│       ├── rainy_day.png
│       ├── rainy_night.png
│       ├── humid_day.png
│       ├── humid_night.png
│       ├── cool_day.png
│       └── cool_night.png
│
└── outputs/
    ├── dashboard.png
    ├── multiple_cities.png
    ├── light_mode.png
    └── dark_mode.png
```

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/JoydeepTheDeveloper/SkyCast-Weather-Monitor.git
```

### 2. Navigate to the Project Directory

```bash
cd SkyCast-Weather-Monitor
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the API Key

Create a `.env` file in the project root directory:

```env
OPENWEATHER_API_KEY=your_actual_api_key_here
```

Get your API key from [OpenWeatherMap](https://openweathermap.org/api).

### 6. Run the Application

```bash
python weather.py
```

---

## 🌦️ Weather Information

SkyCast displays the following information:

| Parameter | Description |
|---|---|
| Temperature | Current temperature in °C |
| Feels Like | Perceived temperature |
| Humidity | Relative humidity in % |
| Wind Speed | Wind speed in km/h |
| Pressure | Atmospheric pressure in hPa |
| Visibility | Visibility distance in km |
| Weather Condition | Current weather description |
| Day/Night | Based on local sunrise and sunset timestamps |

---

## 🔄 How It Works

1. The application initializes the CustomTkinter interface.
2. Default cities are added to the dashboard.
3. Weather requests are submitted to a background thread pool.
4. OpenWeatherMap API returns current weather information.
5. Results are transferred to the main GUI thread through a thread-safe queue.
6. Weather cards are updated with the latest information and corresponding PNG icons.
7. The application automatically refreshes the dashboard every five minutes.

---

## 🚀 Future Improvements

- Weather forecasts for the next 5–7 days.
- Interactive temperature and humidity charts.
- Weather alerts and notifications.
- Search suggestions for cities.
- Historical weather data.
- Improved weather animations and dashboard visualizations.

---

## 👨‍💻 Author

**Joydeep Dutta**

Computer Science & Engineering Student | Python Developer | AI/ML & Computer Vision Enthusiast

---

## 📄 License

This project is intended for educational and portfolio purposes. You may modify and extend it with appropriate attribution.

---

**SkyCast – Stay Updated. Stay Ahead.** 🌤️