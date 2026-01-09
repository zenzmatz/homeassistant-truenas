"""Constants for the TrueNAS Scale integration."""

DOMAIN = "truenas"
NAME = "TrueNAS Scale"

# Config flow
CONF_HOST = "host"
CONF_API_KEY = "api_key"
CONF_VERIFY_SSL = "verify_ssl"
CONF_SCAN_INTERVAL = "scan_interval"

# Defaults
DEFAULT_SCAN_INTERVAL = 60
DEFAULT_VERIFY_SSL = True
DEFAULT_PORT = 443

# Attributes
ATTR_CPU_USAGE = "cpu_usage"
ATTR_MEMORY_USAGE = "memory_usage"
ATTR_STORAGE_USAGE = "storage_usage"
ATTR_AVAILABLE_UPDATES = "available_updates"
ATTR_SYSTEM_INFO = "system_info"
ATTR_POOLS = "pools"
ATTR_APPS = "apps"

# Sensor types
SENSOR_TYPES = {
    "cpu_usage": {
        "name": "CPU Usage",
        "unit": "%",
        "icon": "mdi:chip",
    },
    "memory_usage": {
        "name": "Memory Usage",
        "unit": "%",
        "icon": "mdi:memory",
    },
    "system_load_1": {
        "name": "System Load (1 min)",
        "unit": "",
        "icon": "mdi:gauge",
    },
    "system_load_5": {
        "name": "System Load (5 min)",
        "unit": "",
        "icon": "mdi:gauge",
    },
    "system_load_15": {
        "name": "System Load (15 min)",
        "unit": "",
        "icon": "mdi:gauge",
    },
    "uptime": {
        "name": "Uptime",
        "unit": "s",
        "icon": "mdi:clock-outline",
    },
    "available_updates": {
        "name": "Available Updates",
        "unit": "updates",
        "icon": "mdi:package-up",
    },
}
