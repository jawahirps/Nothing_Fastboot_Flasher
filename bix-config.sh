#!/usr/bin/env bash
# Bix Connection Configuration Module
# Provides functions to load and manage Bix platform connection settings

set -e

# Default configuration
BIX_DEFAULT_URL="https://bix.ghafservices.com"
BIX_CONFIG_FILE="${BIX_CONFIG_FILE:-./.env}"
BIX_DEBUG="${BIX_DEBUG:-false}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Load configuration from .env file
bix_load_config() {
	if [ ! -f "$BIX_CONFIG_FILE" ]; then
		bix_log_error "Configuration file not found: $BIX_CONFIG_FILE"
		bix_log_info "Copy .env.example to .env and configure your Bix credentials"
		return 1
	fi

	# Source the configuration file
	# shellcheck source=.env.example
	source "$BIX_CONFIG_FILE"

	# Set defaults if not specified
	BIX_API_URL="${BIX_API_URL:-$BIX_DEFAULT_URL}"
	BIX_TIMEOUT="${BIX_TIMEOUT:-30}"
	BIX_DEBUG="${BIX_DEBUG:-false}"

	bix_log_debug "Configuration loaded from $BIX_CONFIG_FILE"
	return 0
}

# Test connection to Bix API
bix_test_connection() {
	bix_load_config || return 1

	bix_log_info "Testing connection to Bix at $BIX_API_URL..."

	local response
	response=$(curl -s -w "\n%{http_code}" -m "$BIX_TIMEOUT" "$BIX_API_URL" 2>&1) || true

	local http_code
	http_code=$(echo "$response" | tail -n 1)

	if [ -z "$http_code" ]; then
		bix_log_error "Failed to connect to Bix: No response"
		return 1
	fi

	if [ "$http_code" -ge 200 ] && [ "$http_code" -lt 400 ]; then
		bix_log_success "Successfully connected to Bix (HTTP $http_code)"
		return 0
	else
		bix_log_error "Failed to connect to Bix (HTTP $http_code)"
		return 1
	fi
}

# Validate configuration requirements
bix_validate_config() {
	bix_load_config || return 1

	local valid=true

	if [ -z "$BIX_API_URL" ]; then
		bix_log_error "BIX_API_URL is not configured"
		valid=false
	fi

	if [ -z "$BIX_API_KEY" ]; then
		bix_log_warn "BIX_API_KEY is not configured (may be required for authenticated endpoints)"
	fi

	if [ "$valid" = true ]; then
		bix_log_success "Configuration is valid"
		return 0
	else
		return 1
	fi
}

# Send HTTP request to Bix API
bix_api_request() {
	local method="$1"
	local endpoint="$2"
	local data="$3"

	bix_load_config || return 1

	local url="$BIX_API_URL$endpoint"
	local curl_opts=("-X" "$method" "-m" "$BIX_TIMEOUT")

	# Add authentication headers if API key is configured
	if [ -n "$BIX_API_KEY" ]; then
		curl_opts+=("-H" "Authorization: Bearer $BIX_API_KEY")
	fi

	# Add content type for JSON requests
	curl_opts+=("-H" "Content-Type: application/json")
	curl_opts+=("-H" "User-Agent: Nothing-Fastboot-Flasher/1.0")

	# Add proxy settings if configured
	if [ -n "$BIX_PROXY" ]; then
		curl_opts+=("-x" "$BIX_PROXY")
		if [ -n "$BIX_PROXY_USER" ] && [ -n "$BIX_PROXY_PASS" ]; then
			curl_opts+=("-U" "$BIX_PROXY_USER:$BIX_PROXY_PASS")
		fi
	fi

	# Add request data if provided
	if [ -n "$data" ]; then
		curl_opts+=("-d" "$data")
	fi

	bix_log_debug "Making $method request to $url"

	curl -s "${curl_opts[@]}" "$url"
}

# Logging functions
bix_log_info() {
	echo -e "${GREEN}[Bix]${NC} $1"
}

bix_log_success() {
	echo -e "${GREEN}[Bix SUCCESS]${NC} $1"
}

bix_log_warn() {
	echo -e "${YELLOW}[Bix WARNING]${NC} $1"
}

bix_log_error() {
	echo -e "${RED}[Bix ERROR]${NC} $1" >&2
}

bix_log_debug() {
	if [ "$BIX_DEBUG" = true ]; then
		echo -e "${YELLOW}[Bix DEBUG]${NC} $1"
	fi
}

# Export functions
export -f bix_load_config
export -f bix_test_connection
export -f bix_validate_config
export -f bix_api_request
export -f bix_log_info
export -f bix_log_success
export -f bix_log_warn
export -f bix_log_error
export -f bix_log_debug
