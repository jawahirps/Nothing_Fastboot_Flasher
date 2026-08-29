/**
 * TypeScript type definitions for Nothing Device Manager
 */

export type DeviceState = 'connected' | 'bootloader' | 'recovery' | 'offline' | 'unknown';

export interface Device {
  serial_number: string;
  manufacturer: string;
  model: string;
  state: DeviceState;
  android_version?: string;
  sdk_level?: number;
  battery_level?: number;
  bootloader_version?: string;
  device_name?: string;
}

export interface DeviceListResponse {
  devices: Device[];
  total: number;
}

export interface ROM {
  filename: string;
  size: number;
  path: string;
  checksum?: string;
  created_at?: string;
}

export interface ROMListResponse {
  roms: ROM[];
  total: number;
  rom_directory: string;
}

export interface FlashingRequest {
  device_serial: string;
  rom_path: string;
  skip_backup?: boolean;
  verify_only?: boolean;
}

export interface FlashingResponse {
  session_id: string;
  device_serial: string;
  status: string;
  message: string;
}

export type FlashingStatus = 'initializing' | 'in_progress' | 'completed' | 'failed' | 'cancelled';

export interface FlashingSession {
  device_serial: string;
  rom_path: string;
  status: FlashingStatus;
  progress: number;
  stage: string;
  message: string;
}

export interface ProgressUpdate {
  session_id: string;
  status: FlashingStatus;
  stage: string;
  progress: number;
  message: string;
  timestamp: string;
}

export interface DeviceHealth {
  serial_number: string;
  healthy: boolean;
  battery_level: number;
  storage_available: number;
  thermal_status: string;
  issues: string[];
}

export interface ApiError {
  detail: string;
  error_code?: string;
}

export interface ApiResponse<T> {
  data?: T;
  error?: ApiError;
  status: number;
}
