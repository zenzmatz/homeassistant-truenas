# TrueNAS Scale Integration for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/custom-components/hacs)

Monitor your TrueNAS Scale server directly from Home Assistant using the TrueNAS JSON-RPC 2.0 API.

## Features

- 🖥️ **System Monitoring**
  - CPU usage
  - Memory usage
  - System load averages (1, 5, 15 minutes)
  - System uptime

- 💾 **Storage Monitoring**
  - Pool usage percentages
  - Pool health status
  - Total, allocated, and free space per pool

- 🔄 **Update Monitoring**
  - Available system updates
  - Version information
  - Changelog details

- ⚙️ **Additional Information**
  - Installed applications
  - Disk information
  - Service status

## Installation

### HACS (Recommended)

1. Open HACS in your Home Assistant instance
2. Click on "Integrations"
3. Click the three dots in the top right corner
4. Select "Custom repositories"
5. Add the URL: `https://github.com/zenzmatz/homeassistant-truenas`
6. Select category: "Integration"
7. Click "Add"
8. Search for "TrueNAS Scale" and install it
9. Restart Home Assistant

### Manual Installation

1. Copy the `custom_components/truenas` folder to your Home Assistant's `custom_components` directory
2. Restart Home Assistant

## Configuration

1. Go to Settings → Devices & Services
2. Click "+ Add Integration"
3. Search for "TrueNAS Scale"
4. Enter your TrueNAS connection details:
   - **Host**: IP address or hostname of your TrueNAS server
   - **API Key**: Your TrueNAS API key (see below)
   - **Port**: HTTPS port (default: 443)
   - **Verify SSL**: Whether to verify SSL certificates
   - **Scan Interval**: How often to update data (default: 60 seconds)

### Generating an API Key

1. Log in to your TrueNAS Scale web interface
2. Go to the top-right menu and click on "Settings"
3. Navigate to "API Keys"
4. Click "Add" to create a new API key
5. Give it a name (e.g., "Home Assistant")
6. Copy the generated API key (you won't be able to see it again!)
7. Use this key in the Home Assistant integration setup

## Sensors

The integration creates the following sensors:

### System Sensors
- `sensor.truenas_<hostname>_cpu_usage` - CPU usage percentage
- `sensor.truenas_<hostname>_memory_usage` - Memory usage percentage
- `sensor.truenas_<hostname>_system_load_1_min` - 1-minute load average
- `sensor.truenas_<hostname>_system_load_5_min` - 5-minute load average
- `sensor.truenas_<hostname>_system_load_15_min` - 15-minute load average
- `sensor.truenas_<hostname>_uptime` - System uptime in seconds
- `sensor.truenas_<hostname>_available_updates` - Number of available updates

### Storage Sensors
- `sensor.truenas_<hostname>_pool_<pool_name>_usage` - Usage percentage for each pool

Each sensor includes additional attributes with detailed information.

## Example Automations

### Notify on High CPU Usage

```yaml
automation:
  - alias: "TrueNAS High CPU Alert"
    trigger:
      - platform: numeric_state
        entity_id: sensor.truenas_server_cpu_usage
        above: 80
        for:
          minutes: 5
    action:
      - service: notify.notify
        data:
          message: "TrueNAS CPU usage is above 80%"
```

### Notify on Available Updates

```yaml
automation:
  - alias: "TrueNAS Update Available"
    trigger:
      - platform: state
        entity_id: sensor.truenas_server_available_updates
        to: "1"
    action:
      - service: notify.notify
        data:
          message: "New TrueNAS update available: {{ state_attr('sensor.truenas_server_available_updates', 'version') }}"
```

### Alert on Pool Storage

```yaml
automation:
  - alias: "TrueNAS Pool Nearly Full"
    trigger:
      - platform: numeric_state
        entity_id: sensor.truenas_server_pool_main_usage
        above: 85
    action:
      - service: notify.notify
        data:
          message: "TrueNAS pool 'main' is {{ states('sensor.truenas_server_pool_main_usage') }}% full"
```

## Troubleshooting

### Connection Issues

- Verify your TrueNAS server is reachable from Home Assistant
- Check that the API key is valid and has not expired
- Ensure the correct port is configured (default: 443)
- If using self-signed certificates, try disabling SSL verification

### No Data or Errors

- Check the Home Assistant logs for detailed error messages
- Verify the API key has the necessary permissions
- Ensure your TrueNAS Scale version is 22.02 or newer
- Try regenerating the API key

### Debug Logging

To enable debug logging, add this to your `configuration.yaml`:

```yaml
logger:
  default: info
  logs:
    custom_components.truenas: debug
```

## Requirements

- Home Assistant 2023.1 or newer
- TrueNAS Scale 22.02 or newer
- Valid API key with read permissions

## Support

If you encounter issues or have feature requests:

1. Check the [GitHub Issues](https://github.com/zenzmatz/homeassistant-truenas/issues)
2. Search for existing issues or create a new one
3. Provide logs and configuration details (remove sensitive information!)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Credits

Developed by [@zenzmatz](https://github.com/zenzmatz)

## Changelog

### Version 1.0.0
- Initial release
- System monitoring (CPU, memory, load, uptime)
- Storage pool monitoring
- Update monitoring
- HACS compatibility
