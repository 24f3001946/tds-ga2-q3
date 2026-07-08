from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import yaml
import os

app = FastAPI(title="TDS GA2 Q3")

# Load .env
load_dotenv()

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Default configuration
DEFAULTS = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}

@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):
    # Start with defaults
    config = DEFAULTS.copy()

    # ----------------------------
    # 1. config.development.yaml
    # ----------------------------
    try:
        with open("config.development.yaml", "r") as f:
            yaml_config = yaml.safe_load(f)
            if yaml_config:
                config.update(yaml_config)
    except Exception:
        pass

    # ----------------------------
    # 2. .env
    # ----------------------------
    if os.getenv("NUM_WORKERS"):
        config["workers"] = int(os.getenv("NUM_WORKERS"))

    if os.getenv("APP_DEBUG"):
        config["debug"] = os.getenv("APP_DEBUG").lower() in [
            "true", "1", "yes", "on"
        ]

    if os.getenv("APP_LOG_LEVEL"):
        config["log_level"] = os.getenv("APP_LOG_LEVEL")

    if os.getenv("APP_API_KEY"):
        config["api_key"] = os.getenv("APP_API_KEY")

    # ----------------------------
    # 3. OS Environment Variables
    # ----------------------------
    if os.getenv("APP_PORT"):
        config["port"] = int(os.getenv("APP_PORT"))

    if os.getenv("APP_LOG_LEVEL"):
        config["log_level"] = os.getenv("APP_LOG_LEVEL")

    if os.getenv("APP_API_KEY"):
        config["api_key"] = os.getenv("APP_API_KEY")

    # ----------------------------
    # 4. CLI Overrides
    # Example:
    # ?set=port=9000&set=debug=true
    # ----------------------------
    for item in set:
        if "=" not in item:
            continue

        key, value = item.split("=", 1)

        if key in ["port", "workers"]:
            config[key] = int(value)

        elif key == "debug":
            config[key] = value.lower() in [
                "true", "1", "yes", "on"
            ]

        else:
            config[key] = value

    # Never expose the real API key
    config["api_key"] = "****"

    return config
