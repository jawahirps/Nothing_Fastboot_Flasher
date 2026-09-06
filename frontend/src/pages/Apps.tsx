import React, { useState, useEffect } from 'react';
import {
  Box,
  Button,
  Card,
  CardContent,
  Container,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Grid,
  LinearProgress,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
  CircularProgress,
  Alert,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
} from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import DeleteIcon from '@mui/icons-material/Delete';
import GetAppIcon from '@mui/icons-material/GetApp';
import { useSnackbar } from 'notistack';
import api from '../services/api';

interface App {
  filename: string;
  size: number;
  path: string;
  created_at: string;
  type: string;
}

interface Device {
  serial_number: string;
  manufacturer: string;
  model: string;
  state: string;
}

export default function Apps() {
  const { enqueueSnackbar } = useSnackbar();
  const [apps, setApps] = useState<App[]>([]);
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [selectedDevice, setSelectedDevice] = useState('');
  const [selectedApp, setSelectedApp] = useState('');
  const [sideloadDialogOpen, setSideloadDialogOpen] = useState(false);
  const [sideloadProgress, setSideloadProgress] = useState(0);

  useEffect(() => {
    loadApps();
    loadDevices();
    const interval = setInterval(loadDevices, 3000);
    return () => clearInterval(interval);
  }, []);

  const loadApps = async () => {
    try {
      setLoading(true);
      const response = await api.get('/api/apps/list');
      setApps(response.data.apps);
    } catch (error) {
      enqueueSnackbar('Failed to load apps', { variant: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const loadDevices = async () => {
    try {
      const response = await api.get('/api/devices/list');
      setDevices(response.data.devices);
    } catch (error) {
      console.error('Failed to load devices');
    }
  };

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      if (!file.name.endsWith('.apk')) {
        enqueueSnackbar('Only APK files are allowed', { variant: 'error' });
        return;
      }
      setSelectedFile(file);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      enqueueSnackbar('Please select a file', { variant: 'warning' });
      return;
    }

    try {
      setUploading(true);
      const formData = new FormData();
      formData.append('file', selectedFile);

      const response = await api.post('/api/apps/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });

      enqueueSnackbar(`Uploaded: ${response.data.filename}`, { variant: 'success' });
      setSelectedFile(null);
      loadApps();
    } catch (error) {
      enqueueSnackbar('Upload failed', { variant: 'error' });
    } finally {
      setUploading(false);
    }
  };

  const handleDeleteApp = async (appName: string) => {
    if (!window.confirm(`Delete ${appName}?`)) return;

    try {
      await api.delete(`/api/apps/${appName}`);
      enqueueSnackbar('App deleted', { variant: 'success' });
      loadApps();
    } catch (error) {
      enqueueSnackbar('Failed to delete app', { variant: 'error' });
    }
  };

  const handleSideloadOpen = () => {
    if (!selectedDevice || !selectedApp) {
      enqueueSnackbar('Select device and app', { variant: 'warning' });
      return;
    }
    setSideloadDialogOpen(true);
  };

  const handleSideload = async () => {
    try {
      setSideloadProgress(10);
      const response = await api.post(`/api/apps/sideload/${selectedDevice}`, {
        app_name: selectedApp,
      });

      setSideloadProgress(50);
      enqueueSnackbar(response.data.message, { variant: 'info' });
      setSideloadProgress(100);

      setTimeout(() => {
        setSideloadDialogOpen(false);
        setSideloadProgress(0);
      }, 1000);
    } catch (error) {
      enqueueSnackbar('Sideload failed', { variant: 'error' });
      setSideloadProgress(0);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString();
  };

  return (
    <Container maxWidth="lg" sx={{ py: 3 }}>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        📱 App Sideloading
      </Typography>

      <Grid container spacing={3}>
        {/* Upload Section */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Upload APK Files
              </Typography>
              <Box sx={{ mt: 2 }}>
                <input
                  accept=".apk"
                  style={{ display: 'none' }}
                  id="apk-input"
                  type="file"
                  onChange={handleFileSelect}
                />
                <label htmlFor="apk-input" style={{ width: '100%' }}>
                  <Button
                    variant="outlined"
                    component="span"
                    fullWidth
                    startIcon={<CloudUploadIcon />}
                    disabled={uploading}
                  >
                    Choose APK
                  </Button>
                </label>

                {selectedFile && (
                  <Typography variant="body2" sx={{ mt: 1, mb: 1 }}>
                    Selected: {selectedFile.name}
                  </Typography>
                )}

                <Button
                  variant="contained"
                  fullWidth
                  onClick={handleUpload}
                  disabled={!selectedFile || uploading}
                  sx={{ mt: 1 }}
                >
                  {uploading ? <CircularProgress size={24} /> : 'Upload'}
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Sideload Section */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Install App on Device
              </Typography>

              <FormControl fullWidth sx={{ mt: 2, mb: 2 }}>
                <InputLabel>Device</InputLabel>
                <Select
                  value={selectedDevice}
                  onChange={(e) => setSelectedDevice(e.target.value)}
                  label="Device"
                >
                  {devices.map((device) => (
                    <MenuItem key={device.serial_number} value={device.serial_number}>
                      {device.manufacturer} {device.model} ({device.state})
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <FormControl fullWidth sx={{ mb: 2 }}>
                <InputLabel>Application</InputLabel>
                <Select
                  value={selectedApp}
                  onChange={(e) => setSelectedApp(e.target.value)}
                  label="Application"
                >
                  {apps.map((app) => (
                    <MenuItem key={app.filename} value={app.filename}>
                      {app.filename}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <Button
                variant="contained"
                fullWidth
                onClick={handleSideloadOpen}
                startIcon={<GetAppIcon />}
                disabled={!selectedDevice || !selectedApp}
              >
                Sideload
              </Button>
            </CardContent>
          </Card>
        </Grid>

        {/* Apps List */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Available APK Files ({apps.length})
              </Typography>

              {loading ? (
                <CircularProgress />
              ) : apps.length === 0 ? (
                <Alert severity="info">No APK files uploaded yet. Upload one to get started!</Alert>
              ) : (
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
                        <TableCell>Filename</TableCell>
                        <TableCell align="right">Size</TableCell>
                        <TableCell>Uploaded</TableCell>
                        <TableCell align="center">Actions</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {apps.map((app) => (
                        <TableRow key={app.filename}>
                          <TableCell>{app.filename}</TableCell>
                          <TableCell align="right">{formatFileSize(app.size)}</TableCell>
                          <TableCell>{formatDate(app.created_at)}</TableCell>
                          <TableCell align="center">
                            <Button
                              size="small"
                              color="error"
                              onClick={() => handleDeleteApp(app.filename)}
                              startIcon={<DeleteIcon />}
                            >
                              Delete
                            </Button>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Sideload Progress Dialog */}
      <Dialog open={sideloadDialogOpen} onClose={() => setSideloadDialogOpen(false)}>
        <DialogTitle>Installing App...</DialogTitle>
        <DialogContent>
          <Box sx={{ py: 2 }}>
            <Typography variant="body2" gutterBottom>
              Device: {selectedDevice}
            </Typography>
            <Typography variant="body2" gutterBottom>
              App: {selectedApp}
            </Typography>
            <LinearProgress variant="determinate" value={sideloadProgress} sx={{ mt: 2 }} />
            <Typography variant="caption" sx={{ mt: 1, display: 'block' }}>
              {sideloadProgress}% Complete
            </Typography>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSideloadDialogOpen(false)}>Close</Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
}
