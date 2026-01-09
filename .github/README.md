# TrueNAS Scale Home Assistant Integration

This repository contains a custom Home Assistant integration for monitoring TrueNAS Scale servers.

For installation instructions and documentation, see the [README](README.md).

## Development

To contribute to this project:

1. Fork this repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Project Structure

```
custom_components/truenas/
├── __init__.py          # Integration setup and coordinator
├── api.py               # TrueNAS API client (JSON-RPC 2.0)
├── config_flow.py       # Configuration flow for UI setup
├── const.py             # Constants and configuration
├── manifest.json        # Integration metadata
├── sensor.py            # Sensor entities
├── strings.json         # UI strings
└── translations/        # Localization files
    └── en.json
```

### Testing

Before submitting changes:

1. Test with a real TrueNAS Scale instance
2. Verify all sensors work correctly
3. Check logs for errors
4. Test configuration flow
5. Ensure HACS compatibility

## License

MIT License - see [LICENSE](LICENSE) file
