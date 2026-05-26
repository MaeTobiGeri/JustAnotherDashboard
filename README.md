# JustAnotherDashboard

A customizable, terminal-based dashboard written in Python. It displays a personalized greeting, a custom image, system information, and local weather data, all themed to match your system using Pywal (if available).

## Features

- **Terminal Image Display:** Renders a custom image directly in your terminal using `term-image`.
- **Weather Information:** Fetches real-time weather data via the OpenWeatherMap API. Can automatically detect your location using IP geolocation or be set to a specific city. You need to set your Api key here!
- **System Monitoring:** Displays current CPU and Memory (RAM) usage.
- **Dynamic Greetings:** Changes greetings based on the current local temperature.
- **Pywal Integration:** Automatically uses your current Pywal color scheme (`~/.cache/wal/colors.json`) for styling the dashboard text. Fallback colors are provided if Pywal is not used.

## Prerequisites

Ensure you have Python 3 installed. You will need the following Python packages:

- `requests`
- `psutil`
- `term-image`

You can install the required packages using pip:

```bash
pip install requests psutil term-image
```

## Configuration

On the first run, the script will automatically create a configuration file at:
`~/.config/JustAnotherDashboard/config.json` (or your `$XDG_CONFIG_HOME`).

The default configuration looks like this:

```json
{
    "user": {
        "image_path": "/home/Lava-user/wallpaper/Test.jpg",
        "image_width": 40
    },
    "weather": {
        "api_key": "INPUT YOUR API KEY HERE",
        "city": "Kiel",
        "autoLocate": false
    },
    "theme": {
        "use_pywal": true
    }
}
```

### Configuration Options:

- **`user.image_path`**: Absolute path to the image you want to display in the terminal.
- **`user.image_width`**: The width of the rendered terminal image.
- **`weather.api_key`**: Your OpenWeatherMap API key.
- **`weather.city`**: The city to get weather data for (used if `autoLocate` is `false`).
- **`weather.autoLocate`**: Set to `true` to automatically determine your city based on your IP address.
- **`theme.use_pywal`**: Set to `true` to use your Pywal colors. If `false` or if Pywal colors cannot be found, default ANSI colors are used.

## Usage

Run the script using Python:

```bash
python3 main.py
```

You can add this to your shell's startup file (e.g., `.bashrc` or `.zshrc`) to see your dashboard every time you open a new terminal.
