# Bix Platform Connection Setup

This document describes how to configure and connect the Nothing Fastboot Flasher to the Bix revenue-intelligence platform.

## Overview

The Bix connection module allows you to integrate device flashing operations with the Bix platform for tracking and monitoring purposes.

## Prerequisites

- Bash (Linux/macOS) or compatible shell
- `curl` utility installed and accessible
- Bix API credentials (API Key and optionally API Secret)
- Network access to https://bix.ghafservices.com

## Configuration Steps

### 1. Create Configuration File

Copy the example configuration:

```bash
cp .env.example .env
```

### 2. Add Your Credentials

Edit `.env` and configure your Bix connection details:

```bash
# Bix Configuration
BIX_API_URL=https://bix.ghafservices.com
BIX_API_KEY=your_api_key_here
BIX_API_SECRET=your_api_secret_here
BIX_TIMEOUT=30
BIX_DEBUG=false
```

**Important Security Notes:**
- Never commit `.env` to version control
- Keep your API credentials secure
- Use environment variables for sensitive data in CI/CD environments

### 3. Test Connection (Optional)

To verify your configuration works:

```bash
source bix-config.sh
bix_test_connection
```

Expected output:
```
[Bix] Testing connection to Bix at https://bix.ghafservices.com...
[Bix SUCCESS] Successfully connected to Bix (HTTP 200)
```

## Usage

### In Bash Scripts

Source the configuration module at the beginning of your script:

```bash
#!/usr/bin/env bash

# Load Bix configuration
source bix-config.sh

# Use Bix functions
if bix_load_config; then
    echo "Bix is configured and ready"
fi
```

### Making API Requests

To send data to Bix:

```bash
# Simple GET request
response=$(bix_api_request "GET" "/api/v1/status")

# POST request with JSON data
data='{"device_id":"123","status":"flashing"}'
response=$(bix_api_request "POST" "/api/v1/flash-events" "$data")

echo "$response"
```

### Validation

Check if configuration is valid:

```bash
if bix_validate_config; then
    echo "Configuration is valid"
else
    echo "Configuration is missing required values"
fi
```

## Environment Variables

Configure via environment variables instead of `.env` file:

```bash
export BIX_API_URL="https://bix.ghafservices.com"
export BIX_API_KEY="your_api_key"
export BIX_DEBUG="true"

source bix-config.sh
bix_test_connection
```

### Proxy Configuration

If behind a corporate firewall:

```bash
export BIX_PROXY="http://proxy.corporate.com:8080"
export BIX_PROXY_USER="username"
export BIX_PROXY_PASS="password"
```

## API Integration Points

The following integration points can be configured:

- **Device Status Tracking**: Send device flashing status updates
- **Operation Logging**: Log flasher operations to Bix
- **Error Reporting**: Report flashing errors and diagnostics
- **Device Information**: Register and update device information

## Troubleshooting

### Connection Test Fails

1. Verify network connectivity:
   ```bash
   curl -I https://bix.ghafservices.com
   ```

2. Check firewall/proxy settings:
   ```bash
   # Test with proxy
   curl -x http://proxy:8080 https://bix.ghafservices.com
   ```

3. Enable debug logging:
   ```bash
   export BIX_DEBUG=true
   bix_test_connection
   ```

### Authentication Errors

1. Verify API credentials are correct in `.env`
2. Check if API key has expired
3. Ensure API key has required permissions

### Timeout Issues

Increase the timeout value:

```bash
export BIX_TIMEOUT=60
```

## Security Considerations

1. **Never commit credentials** - `.env` is listed in `.gitignore`
2. **Use strong API keys** - Rotate credentials regularly
3. **Enable HTTPS only** - All connections must use HTTPS
4. **Validate certificates** - Curl validates SSL by default
5. **Limit permissions** - API keys should have minimal required permissions

## Integration Examples

### Example 1: Report Flashing Start

```bash
#!/usr/bin/env bash
source bix-config.sh

DEVICE_ID="$1"
ROM_VERSION="$2"

data="{
  \"device_id\": \"$DEVICE_ID\",
  \"rom_version\": \"$ROM_VERSION\",
  \"status\": \"started\",
  \"timestamp\": \"$(date -Iseconds)\"
}"

bix_api_request "POST" "/api/v1/flash-events" "$data"
```

### Example 2: Report Flashing Completion

```bash
#!/usr/bin/env bash
source bix-config.sh

DEVICE_ID="$1"
STATUS="$2"
ERROR_MSG="${3:-}"

data="{
  \"device_id\": \"$DEVICE_ID\",
  \"status\": \"$STATUS\",
  \"timestamp\": \"$(date -Iseconds)\"
"

if [ -n "$ERROR_MSG" ]; then
  data="$data,\"error\": \"$ERROR_MSG\""
fi

data="$data}"

bix_api_request "POST" "/api/v1/flash-events" "$data"
```

## Getting Help

For issues with:
- **Bix Platform**: Visit https://bix.ghafservices.com or contact support@ghafservices.com
- **Flasher Scripts**: Check the main README.md
- **Configuration**: Review the example `.env.example` file

## Next Steps

1. Configure `.env` with your Bix credentials
2. Test the connection with `bix_test_connection`
3. Integrate Bix API calls into your flashing workflows
4. Monitor device flashing through the Bix dashboard

---

For more information about Bix, visit: https://bix.ghafservices.com
