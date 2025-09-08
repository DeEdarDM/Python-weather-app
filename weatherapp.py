import requests
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from io import BytesIO

# Replace with your OpenWeatherMap API key
API_KEY = "your_api_key_here"
BASE_URL = "http://api.openweathermap.org/data/2.5/weather?"
FORECAST_URL = "http://api.openweathermap.org/data/2.5/forecast?"

# Default Theme
theme = "dark"

# Theme Colors
themes = {
    "dark": {
        "bg": "#1E1E2F",
        "frame": "#27293D",
        "text": "white",
        "button": "#FF6B6B",
        "button_active": "#FF8787"
    },
    "light": {
        "bg": "#F2F2F2",
        "frame": "#FFFFFF",
        "text": "#000000",
        "button": "#4A90E2",
        "button_active": "#6AA9F2"
    }
}

# Search history (max 5 cities)
history = []

def apply_theme():
    """Apply the current theme to all widgets"""
    colors = themes[theme]
    root.config(bg=colors["bg"])
    top_frame.config(bg=colors["frame"])
    title_label.config(bg=colors["frame"], fg=colors["text"])
    city_entry.config(bg=colors["frame"], fg=colors["text"])
    search_button.config(bg=colors["button"], activebackground=colors["button_active"])
    theme_button.config(bg=colors["button"], activebackground=colors["button_active"])
    history_label.config(bg=colors["frame"], fg=colors["text"])
    result_label.config(bg=colors["bg"], fg=colors["text"])
    forecast_frame.config(bg=colors["frame"])
    forecast_label.config(bg=colors["frame"], fg=colors["text"])
    icon_label.config(bg=colors["bg"])
    history_frame.config(bg=colors["frame"])

def toggle_theme():
    """Switch between light and dark themes"""
    global theme
    theme = "light" if theme == "dark" else "dark"
    theme_button.config(text="🌞 Light Mode" if theme == "dark" else "🌙 Dark Mode")
    apply_theme()

def update_history(city):
    """Update search history with max 5 items"""
    if city not in history:
        history.insert(0, city)  # Add to start
        if len(history) > 5:
            history.pop()  # Keep only 5
    show_history()

def show_history():
    """Display clickable search history"""
    for widget in history_frame.winfo_children():
        widget.destroy()  # Clear old history

    for city in history:
        btn = tk.Button(history_frame, text=city.capitalize(),
                        font=("Arial", 12), relief="flat", 
                        command=lambda c=city: search_from_history(c))
        btn.pack(fill="x", pady=2)

def search_from_history(city):
    """Search weather when history button clicked"""
    city_entry.delete(0, tk.END)
    city_entry.insert(0, city)
    get_weather()

def get_weather():
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("⚠️ Input Error", "Please enter a city name")
        return

    url = BASE_URL + "q=" + city + "&appid=" + API_KEY + "&units=metric"
    forecast_url = FORECAST_URL + "q=" + city + "&appid=" + API_KEY + "&units=metric"

    try:
        response = requests.get(url)
        data = response.json()

        if data["cod"] != "404":
            main = data["main"]
            weather = data["weather"][0]

            # Current Weather
            result = (
                f"{city.capitalize()} 🌍\n"
                f"{main['temp']}°C 🌡️\n"
                f"Humidity: {main['humidity']}% 💧\n"
                f"{weather['description'].capitalize()} ☁️"
            )
            result_label.config(text=result)

            # Icon
            icon_code = weather["icon"]
            icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
            icon_response = requests.get(icon_url)
            img_data = Image.open(BytesIO(icon_response.content))
            img = ImageTk.PhotoImage(img_data)
            icon_label.config(image=img)
            icon_label.image = img

            # Forecast
            forecast_response = requests.get(forecast_url).json()
            forecast_list = forecast_response["list"]

            forecast_text = "📅 5-Day Forecast:\n\n"
            for i in range(0, 40, 8):
                day = forecast_list[i]
                temp = day["main"]["temp"]
                desc = day["weather"][0]["description"].capitalize()
                date = day["dt_txt"].split(" ")[0]
                forecast_text += f"{date} → {temp}°C, {desc}\n\n"

            forecast_label.config(text=forecast_text)

            # Update history
            update_history(city)

        else:
            messagebox.showerror("❌ Error", "City not found!")
    except:
        messagebox.showerror("⚠️ Error", "Unable to fetch weather data. Check your internet.")

# GUI Setup
root = tk.Tk()
root.title("Weather App")
root.geometry("420x750")

# Top Frame
top_frame = tk.Frame(root, bd=0)
top_frame.pack(fill="x", pady=10)

title_label = tk.Label(top_frame, text="🌦 Weather App", font=("Arial", 20, "bold"))
title_label.pack(pady=10)

# City Entry
city_entry = tk.Entry(root, font=("Arial", 16), justify="center", bd=0, relief="flat")
city_entry.pack(pady=10, ipadx=10, ipady=8)

# Buttons Frame
button_frame = tk.Frame(root)
button_frame.pack(pady=5)

search_button = tk.Button(button_frame, text="🔍 Get Weather", font=("Arial", 14, "bold"),
                          command=get_weather, relief="flat", padx=10, pady=5)
search_button.grid(row=0, column=0, padx=5)

theme_button = tk.Button(button_frame, text="🌞 Light Mode", font=("Arial", 14, "bold"),
                         command=toggle_theme, relief="flat", padx=10, pady=5)
theme_button.grid(row=0, column=1, padx=5)

# History Section
history_label = tk.Label(root, text="📜 Search History", font=("Arial", 14, "bold"))
history_label.pack(pady=5)

history_frame = tk.Frame(root)
history_frame.pack(pady=5, fill="x")

# Weather Icon
icon_label = tk.Label(root)
icon_label.pack(pady=10)

# Result
result_label = tk.Label(root, text="", font=("Arial", 16, "bold"), justify="center")
result_label.pack(pady=10)

# Forecast Frame
forecast_frame = tk.Frame(root, bd=0)
forecast_frame.pack(fill="both", expand=True, padx=10, pady=10)

forecast_label = tk.Label(forecast_frame, text="", font=("Arial", 12), justify="left")
forecast_label.pack(pady=10)

# Apply Initial Theme
apply_theme()

root.mainloop()
