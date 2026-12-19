
import tkinter as tk
from tkinter import ttk, messagebox
import requests
import threading
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

API_URL = "https://api.open-meteo.com/v1/forecast"
GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"

BG = "#0B1426"
CARD = "#162640"
ACCENT = "#45B7F5"
WHITE = "#FFFFFF"
MUTED = "#A5B6CC"

WEATHER = {
    0: ("☀", "Açıq hava"),
    1: ("🌤", "Əsasən açıq"),
    2: ("⛅", "Qismən buludlu"),
    3: ("☁", "Buludlu"),
    45: ("🌫", "Dumanlı"),
    48: ("🌫", "Dumanlı"),
    51: ("🌦", "Zəif çiskin"),
    53: ("🌦", "Çiskin"),
    55: ("🌧", "Güclü çiskin"),
    61: ("🌧", "Zəif yağış"),
    63: ("🌧", "Yağış"),
    65: ("🌧", "Güclü yağış"),
    71: ("❄", "Zəif qar"),
    73: ("❄", "Qar"),
    75: ("❄", "Güclü qar"),
    80: ("🌧", "Leysan"),
    81: ("🌧", "Leysan"),
    82: ("🌧", "Güclü leysan"),
    95: ("⛈", "Tufan"),
    96: ("⛈", "Dolu ilə tufan"),
    99: ("⛈", "Güclü dolu")
}

# Əsas pəncərə
root = tk.Tk()
root.title("Weather Pro | Hava Proqnozu")
root.geometry("950x850")
root.minsize(850, 750)
root.configure(bg=BG)

# Üst başlıq
header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=30, pady=20)

tk.Label(
    header,
    text="WEATHER PRO",
    font=("Arial", 24, "bold"),
    bg=BG,
    fg=WHITE
).pack(side="left")

tk.Label(
    header,
    text="REAL-TIME WEATHER",
    font=("Arial", 10),
    bg=BG,
    fg=ACCENT
).pack(side="right")

# Şəhər axtarışı
search_frame = tk.Frame(root, bg=BG)
search_frame.pack(fill="x", padx=30, pady=10)

city_entry = tk.Entry(
    search_frame,
    font=("Arial", 13),
    bg=CARD,
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat",
    width=35
)
city_entry.insert(0, "Bakı")
city_entry.pack(side="left", ipady=12, padx=(0, 10))

search_button = tk.Button(
    search_frame,
    text="ŞƏHƏRİ AXTAR",
    bg=ACCENT,
    fg=WHITE,
    font=("Arial", 10, "bold"),
    relief="flat",
    cursor="hand2",
    padx=20,
    pady=10,
    command=lambda: search_city()
)
search_button.pack(side="left")

status = tk.Label(
    root,
    text="Məlumat gözlənilir...",
    bg=BG,
    fg=MUTED,
    font=("Arial", 10)
)
status.pack(pady=5)

# Cari hava kartı
main_card = tk.Frame(root, bg=CARD, padx=30, pady=20)
main_card.pack(fill="x", padx=30, pady=10)

city_name = tk.Label(
    main_card,
    text="Bakı, Azərbaycan",
    font=("Arial", 19, "bold"),
    bg=CARD,
    fg=WHITE
)
city_name.pack()

weather_icon = tk.Label(
    main_card,
    text="☀",
    font=("Arial", 55),
    bg=CARD,
    fg="#FFD166"
)
weather_icon.pack()

temperature = tk.Label(
    main_card,
    text="--°C",
    font=("Arial", 48, "bold"),
    bg=CARD,
    fg=ACCENT
)
temperature.pack()

description = tk.Label(
    main_card,
    text="Hava məlumatı",
    font=("Arial", 15),
    bg=CARD,
    fg=WHITE
)
description.pack(pady=5)

# Məlumat kartları
info_frame = tk.Frame(root, bg=BG)
info_frame.pack(fill="x", padx=25, pady=15)

def create_card(title):
    card = tk.Frame(info_frame, bg=CARD, padx=15, pady=15)
    card.pack(side="left", expand=True, fill="x", padx=5)

    tk.Label(
        card,
        text=title,
        font=("Arial", 10),
        bg=CARD,
        fg=MUTED
    ).pack()

    value = tk.Label(
        card,
        text="--",
        font=("Arial", 17, "bold"),
        bg=CARD,
        fg=WHITE
    )
    value.pack(pady=8)
    return value

humidity = create_card("RÜTUBƏT")
wind = create_card("KÜLƏK")
feels = create_card("HİSS EDİLƏN")
rain = create_card("YAĞINTI")

# 7 günlük proqnoz
tk.Label(
    root,
    text="7 GÜNLÜK PROQNOZ",
    font=("Arial", 17, "bold"),
    bg=BG,
    fg=WHITE
).pack(anchor="w", padx=35, pady=10)

forecast_frame = tk.Frame(root, bg=BG)
forecast_frame.pack(fill="x", padx=25)

forecast_items = []

for i in range(7):
    card = tk.Frame(
        forecast_frame,
        bg=CARD,
        padx=7,
        pady=12
    )
    card.pack(side="left", expand=True, fill="both", padx=4)

    day = tk.Label(
        card, text="--",
        bg=CARD, fg=MUTED,
        font=("Arial", 9)
    )
    day.pack()

    icon = tk.Label(
        card, text="☀",
        bg=CARD, fg=WHITE,
        font=("Arial", 20)
    )
    icon.pack(pady=5)

    temp = tk.Label(
        card, text="--°",
        bg=CARD, fg=ACCENT,
        font=("Arial", 11, "bold")
    )
    temp.pack()

    forecast_items.append((day, icon, temp))

# Temperatur qrafiki
tk.Label(
    root,
    text="TEMPERATUR QRAFİKİ",
    font=("Arial", 16, "bold"),
    bg=BG,
    fg=WHITE
).pack(anchor="w", padx=35, pady=(20, 5))

chart_frame = tk.Frame(root, bg=CARD)
chart_frame.pack(fill="both", expand=True, padx=30, pady=10)

figure = Figure(figsize=(8, 2.1), dpi=100)
figure.patch.set_facecolor(CARD)

ax = figure.add_subplot(111)
ax.set_facecolor(CARD)

canvas = FigureCanvasTkAgg(figure, master=chart_frame)
canvas.get_tk_widget().pack(fill="both", expand=True)

current_location = {
    "name": "Bakı",
    "latitude": 40.4093,
    "longitude": 49.8671
}

def show_error(error):
    status.config(text="Məlumat alınmadı")
    messagebox.showerror(
        "Xəta",
        f"Problem yarandı:\n{error}"
    )

def update_weather(data, city):
    current = data["current"]
    daily = data["daily"]

    code = current["weather_code"]
    icon, text = WEATHER.get(code, ("🌡", "Naməlum hava"))

    city_name.config(text=city)
    temperature.config(
        text=f'{current["temperature_2m"]}°C'
    )
    weather_icon.config(text=icon)
    description.config(text=text)

    humidity.config(
        text=f'{current["relative_humidity_2m"]}%'
    )
    wind.config(
        text=f'{current["wind_speed_10m"]} km/h'
    )
    feels.config(
        text=f'{current["apparent_temperature"]}°C'
    )
    rain.config(
        text=f'{current["precipitation"]} mm'
    )

    for i in range(7):
        date = daily["time"][i][5:]

        code = daily["weather_code"][i]
        icon, _ = WEATHER.get(code, ("🌡", "Hava"))

        forecast_items[i][0].config(text=date)
        forecast_items[i][1].config(text=icon)
        forecast_items[i][2].config(
            text=(
                f'{daily["temperature_2m_max"][i]}° / '
                f'{daily["temperature_2m_min"][i]}°'
            )
        )

    # Temperatur qrafiki
    ax.clear()
    ax.set_facecolor(CARD)

    dates = [d[5:] for d in daily["time"]]
    max_temp = daily["temperature_2m_max"]
    min_temp = daily["temperature_2m_min"]

    ax.plot(
        dates, max_temp,
        color="#45B7F5",
        marker="o",
        label="Maksimum"
    )

    ax.plot(
        dates, min_temp,
        color="#FFD166",
        marker="o",
        label="Minimum"
    )

    ax.fill_between(
        range(7),
        min_temp,
        max_temp,
        color="#45B7F5",
        alpha=0.12
    )

    ax.set_xticks(range(7))
    ax.set_xticklabels(dates, color=WHITE, fontsize=8)
    ax.tick_params(colors=WHITE)
    ax.grid(alpha=0.15)
    ax.legend(
        facecolor=CARD,
        labelcolor=WHITE,
        fontsize=8
    )

    for spine in ax.spines.values():
        spine.set_color(CARD)

    figure.tight_layout()
    canvas.draw()

    status.config(text="Məlumat uğurla yeniləndi")

def load_weather(latitude, longitude, city):
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "weather_code",
            "wind_speed_10m"
        ],
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_probability_max",
            "weather_code"
        ],
        "timezone": "auto",
        "forecast_days": 7
    }

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=15
        )
        response.raise_for_status()
        data = response.json()

        root.after(0, lambda: update_weather(data, city))

    except (requests.exceptions.RequestException,
            ValueError, KeyError, IndexError) as error:
        root.after(0, lambda: show_error(error))

def search_city():
    city = city_entry.get().strip()

    if not city:
        messagebox.showwarning(
            "Diqqət",
            "Şəhər adını daxil et."
        )
        return

    status.config(text="Şəhər axtarılır...")
    search_button.config(state="disabled")

    def worker():
        try:
            response = requests.get(
                GEO_URL,
                params={
                    "name": city,
                    "count": 1,
                    "language": "az",
                    "format": "json"
                },
                timeout=15
            )
            response.raise_for_status()

            results = response.json().get("results", [])

            if not results:
                raise ValueError("Şəhər tapılmadı.")

            place = results[0]
            name = place["name"]
            country = place.get("country", "")

            full_name = f"{name}, {country}"

            root.after(
                0,
                lambda: load_selected_city(
                    place["latitude"],
                    place["longitude"],
                    full_name
                )
            )

        except (requests.exceptions.RequestException,
                ValueError, KeyError) as error:
            root.after(0, lambda: show_error(error))

        finally:
            root.after(
                0,
                lambda: search_button.config(state="normal")
            )

    threading.Thread(target=worker, daemon=True).start()

def load_selected_city(lat, lon, name):
    status.config(text="Hava məlumatları yüklənir...")

    threading.Thread(
        target=load_weather,
        args=(lat, lon, name),
        daemon=True
    ).start()

def initial_load():
    load_selected_city(
        40.4093,
        49.8671,
        "Bakı, Azərbaycan"
    )

# Enter düyməsi ilə də axtarış
city_entry.bind(
    "<Return>",
    lambda event: search_city()
)

# İlk məlumatları gətir
initial_load()

root.mainloop()
