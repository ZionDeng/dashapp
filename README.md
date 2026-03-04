# A Simple Dash Template

A lightweight starter project for building Dash applications. Ideal for beginners looking to quickly prototype interactive dashboards.

## Features

- Modular structure with `components`, `pages`, and `callbacks` directories
- Basic styling using CSS in the `assets` folder
- Includes `app.py` as the entry point and `server.py` for deployment-ready setup

## Requirements

- Python 3.7+
- See `requirements.txt` or `Pipfile` for dependencies

## Getting Started

1. Clone this repository.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the app:
   ```bash
   python app.py
   ```
5. Open your browser and go to [http://127.0.0.1:8050/](http://127.0.0.1:8050/).

## Project Structure

```
app.py            # Dash application entry point
server.py         # WSGI server configuration
components/       # Reusable UI components
pages/            # Individual page layouts
callbacks/        # Dash callbacks handlers
assets/           # Static files (CSS, images)
config/           # Configuration and data files
``` 

## Deployment

You can deploy the app using any WSGI-compatible server by pointing it at `server.py`.

