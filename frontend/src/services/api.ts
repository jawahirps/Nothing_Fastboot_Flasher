/**
 * API Client for Nothing Device Manager Backend
 */

import axios, { AxiosInstance } from 'axios';
import {
  Device,
  DeviceListResponse,
  ROM,
  ROMListResponse,
  FlashingRequest,
  FlashingResponse,
  FlashingSession,
  DeviceHealth,
} from '../types';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';
const WS_BASE_URL = API_BASE_URL.replace(/^http/, 'ws');

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: `${API_BASE_URL}/api`,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        console.error('API Error:', error);
        throw error;
      }
    );
  }

  // Devices
  async listDevices(): Promise<DeviceListResponse> {
    const response = await this.client.get<DeviceListResponse>('/devices/list');
    return response.data;
  }

  async getDevice(serialNumber: string): Promise<Device> {
    const response = await this.client.get<Device>(`/devices/${serialNumber}`);
    return response.data;
  }

  async checkDeviceHealth(serialNumber: string): Promise<DeviceHealth> {
    const response = await this.client.get<DeviceHealth>(`/devices/${serialNumber}/health`);
    return response.data;
  }

  async rebootDevice(serialNumber: string, mode: 'system' | 'bootloader' | 'recovery' = 'system') {
    const response = await this.client.post(`/devices/${serialNumber}/reboot`, null, {
      params: { mode },
    });
    return response.data;
  }

  // ROMs
  async listROMs(): Promise<ROMListResponse> {
    const response = await this.client.get<ROMListResponse>('/roms/list');
    return response.data;
  }

  async uploadROM(file: File): Promise<{ status: string; rom: ROM }> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await this.client.post<{ status: string; rom: ROM }>('/roms/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }

  async deleteROM(filename: string) {
    const response = await this.client.delete(`/roms/${filename}`);
    return response.data;
  }

  async getROMInfo(filename: string): Promise<ROM> {
    const response = await this.client.get<ROM>(`/roms/${filename}`);
    return response.data;
  }

  // Flashing
  async startFlashing(request: FlashingRequest): Promise<FlashingResponse> {
    const response = await this.client.post<FlashingResponse>('/flashing/start', request);
    return response.data;
  }

  async getFlashingStatus(sessionId: string): Promise<FlashingSession> {
    const response = await this.client.get<FlashingSession>(`/flashing/status/${sessionId}`);
    return response.data;
  }

  async cancelFlashing(sessionId: string) {
    const response = await this.client.post(`/flashing/${sessionId}/cancel`);
    return response.data;
  }

  // Health Check
  async healthCheck() {
    const response = await this.client.get('/health', {
      baseURL: API_BASE_URL,
    });
    return response.data;
  }

  // WebSocket for progress
  connectProgressWebSocket(sessionId: string, onMessage: (data: any) => void, onError: (error: Event) => void) {
    const ws = new WebSocket(`${WS_BASE_URL}/ws/progress/${sessionId}`);

    ws.onopen = () => {
      console.log(`WebSocket connected for session ${sessionId}`);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessage(data);
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error);
      }
    };

    ws.onerror = onError;

    ws.onclose = () => {
      console.log(`WebSocket closed for session ${sessionId}`);
    };

    return ws;
  }
}

// Export singleton instance
export const apiClient = new ApiClient();
