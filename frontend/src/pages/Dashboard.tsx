/**
 * Dashboard Page - Overview of devices and recent activities
 */

import React, { useEffect, useState } from 'react';
import {
  Box,
  Container,
  Grid,
  Paper,
  Typography,
  Card,
  CardContent,
  Skeleton,
  Alert,
} from '@mui/material';
import { apiClient } from '../services/api';
import { Device, DeviceListResponse } from '../types';

const Dashboard: React.FC = () => {
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadDevices();
    // Refresh devices every 3 seconds
    const interval = setInterval(loadDevices, 3000);
    return () => clearInterval(interval);
  }, []);

  const loadDevices = async () => {
    try {
      const response = await apiClient.listDevices();
      setDevices(response.devices);
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load devices');
      console.error('Error loading devices:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStateColor = (state: string): 'success' | 'warning' | 'error' | 'default' => {
    switch (state) {
      case 'connected':
        return 'success';
      case 'bootloader':
      case 'recovery':
        return 'warning';
      case 'offline':
        return 'error';
      default:
        return 'default';
    }
  };

  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" component="h1" sx={{ mb: 4, fontWeight: 'bold' }}>
          Dashboard
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 3 }}>
            {error}
          </Alert>
        )}

        <Grid container spacing={3}>
          {/* Summary Cards */}
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>
                  Connected Devices
                </Typography>
                <Typography variant="h5">
                  {devices.filter((d) => d.state === 'connected').length}
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>
                  Total Devices
                </Typography>
                <Typography variant="h5">{devices.length}</Typography>
              </CardContent>
            </Card>
          </Grid>

          {/* Devices List */}
          <Grid item xs={12}>
            <Paper sx={{ p: 3 }}>
              <Typography variant="h6" sx={{ mb: 2 }}>
                Connected Devices
              </Typography>

              {loading ? (
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                  <Skeleton height={80} />
                  <Skeleton height={80} />
                </Box>
              ) : devices.length === 0 ? (
                <Alert severity="info">No devices connected. Connect an Android device via USB.</Alert>
              ) : (
                <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 2 }}>
                  {devices.map((device) => (
                    <Card key={device.serial_number}>
                      <CardContent>
                        <Typography color="textSecondary" gutterBottom>
                          {device.manufacturer} {device.model}
                        </Typography>
                        <Typography variant="h6" sx={{ mb: 1 }}>
                          {device.device_name || device.serial_number}
                        </Typography>
                        <Typography variant="body2" color="textSecondary">
                          Serial: {device.serial_number}
                        </Typography>
                        <Typography variant="body2" sx={{ mt: 1 }}>
                          State:{' '}
                          <span
                            style={{
                              color:
                                device.state === 'connected'
                                  ? '#4caf50'
                                  : device.state === 'offline'
                                    ? '#f44336'
                                    : '#ff9800',
                            }}
                          >
                            {device.state}
                          </span>
                        </Typography>
                        {device.android_version && (
                          <Typography variant="body2" color="textSecondary">
                            Android {device.android_version}
                          </Typography>
                        )}
                        {device.battery_level !== undefined && (
                          <Typography variant="body2" color="textSecondary">
                            Battery: {device.battery_level}%
                          </Typography>
                        )}
                      </CardContent>
                    </Card>
                  ))}
                </Box>
              )}
            </Paper>
          </Grid>
        </Grid>
      </Box>
    </Container>
  );
};

export default Dashboard;
