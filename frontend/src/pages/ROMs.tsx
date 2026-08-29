/**
 * ROMs Management Page
 */

import React, { useEffect, useState } from 'react';
import {
  Box,
  Container,
  Paper,
  Typography,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  LinearProgress,
  Alert,
  Chip,
} from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import DeleteIcon from '@mui/icons-material/Delete';
import { apiClient } from '../services/api';
import { ROM, ROMListResponse } from '../types';

const ROMs: React.FC = () => {
  const [roms, setROMs] = useState<ROM[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [romDirectory, setRomDirectory] = useState<string>('');
  const [deleteConfirm, setDeleteConfirm] = useState<ROM | null>(null);

  useEffect(() => {
    loadROMs();
  }, []);

  const loadROMs = async () => {
    try {
      setLoading(true);
      const response = await apiClient.listROMs();
      setROMs(response.roms);
      setRomDirectory(response.rom_directory);
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load ROMs');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      setUploading(true);
      await apiClient.uploadROM(file);
      await loadROMs();
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to upload ROM');
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (rom: ROM) => {
    try {
      await apiClient.deleteROM(rom.filename);
      await loadROMs();
      setDeleteConfirm(null);
    } catch (err: any) {
      setError(err.message || 'Failed to delete ROM');
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
  };

  const formatDate = (timestamp?: string): string => {
    if (!timestamp) return 'Unknown';
    return new Date(parseInt(timestamp) * 1000).toLocaleDateString();
  };

  return (
    <Container maxWidth="lg">
      <Box sx={{ py: 4 }}>
        <Typography variant="h4" component="h1" sx={{ mb: 4, fontWeight: 'bold' }}>
          ROM Management
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mb: 3 }}>
            {error}
          </Alert>
        )}

        <Paper sx={{ p: 3, mb: 3 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="body2" color="textSecondary">
              Directory: {romDirectory}
            </Typography>
            <Box>
              <input
                accept=".zip"
                style={{ display: 'none' }}
                id="rom-upload-input"
                type="file"
                onChange={handleFileUpload}
                disabled={uploading}
              />
              <label htmlFor="rom-upload-input">
                <Button
                  variant="contained"
                  component="span"
                  startIcon={<CloudUploadIcon />}
                  disabled={uploading}
                >
                  {uploading ? 'Uploading...' : 'Upload ROM'}
                </Button>
              </label>
            </Box>
          </Box>

          {uploading && <LinearProgress sx={{ mb: 2 }} />}
        </Paper>

        {loading ? (
          <Typography>Loading ROMs...</Typography>
        ) : roms.length === 0 ? (
          <Alert severity="info">No ROMs available. Upload a ROM file to get started.</Alert>
        ) : (
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
                  <TableCell>Filename</TableCell>
                  <TableCell align="right">Size</TableCell>
                  <TableCell>Date</TableCell>
                  <TableCell align="center">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {roms.map((rom) => (
                  <TableRow key={rom.filename}>
                    <TableCell>
                      <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                        {rom.filename}
                      </Typography>
                    </TableCell>
                    <TableCell align="right">
                      <Chip label={formatFileSize(rom.size)} size="small" />
                    </TableCell>
                    <TableCell>{formatDate(rom.created_at)}</TableCell>
                    <TableCell align="center">
                      <Button
                        size="small"
                        color="error"
                        startIcon={<DeleteIcon />}
                        onClick={() => setDeleteConfirm(rom)}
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
      </Box>

      {/* Delete Confirmation Dialog */}
      <Dialog open={Boolean(deleteConfirm)} onClose={() => setDeleteConfirm(null)}>
        <DialogTitle>Delete ROM</DialogTitle>
        <DialogContent>
          <Typography>
            Are you sure you want to delete <strong>{deleteConfirm?.filename}</strong>?
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDeleteConfirm(null)}>Cancel</Button>
          <Button
            color="error"
            onClick={() => deleteConfirm && handleDelete(deleteConfirm)}
            variant="contained"
          >
            Delete
          </Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default ROMs;
