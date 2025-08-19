import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Button,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Alert,
  CircularProgress,
  Chip,
} from '@mui/material';
import {
  Upload,
  Add,
  CloudUpload,
  Assessment,
} from '@mui/icons-material';
import axios from 'axios';

function DataManagement() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [uploadDialog, setUploadDialog] = useState(false);
  const [addVehicleDialog, setAddVehicleDialog] = useState(false);
  const [uploadResult, setUploadResult] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);

  const [newVehicle, setNewVehicle] = useState({
    license_plate: '',
    make: '',
    model: '',
    year: new Date().getFullYear(),
    vehicle_type: 'truck'
  });

  const mockStats = {
    total_vehicles: 3,
    total_telemetry_records: 201,
    recent_telemetry_24h: 45,
    average_records_per_vehicle: 67,
    last_updated: new Date().toISOString()
  };

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/v1/data/ingestion/stats');
      setStats(response.data);
    } catch (err) {
      console.log('Using mock data due to API error:', err.message);
      setStats(mockStats);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async () => {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await axios.post(
        'http://localhost:8000/api/v1/data/telemetry/upload-csv',
        formData,
        { headers: { 'Content-Type': 'multipart/form-data' } }
      );
      setUploadResult(response.data);
      fetchStats(); // Refresh stats
    } catch (err) {
      setUploadResult({
        message: 'Upload failed',
        error: err.response?.data?.detail || err.message
      });
    }
  };

  const handleAddVehicle = async () => {
    try {
      await axios.post('http://localhost:8000/api/v1/vehicles/', newVehicle);
      setAddVehicleDialog(false);
      setNewVehicle({
        license_plate: '',
        make: '',
        model: '',
        year: new Date().getFullYear(),
        vehicle_type: 'truck'
      });
      fetchStats(); // Refresh stats
    } catch (err) {
      console.error('Error adding vehicle:', err);
    }
  };

  const generateSampleData = async () => {
    try {
      // This would generate sample telemetry data
      const sampleData = {
        data: [
          {
            vehicle_id: 'FL-001',
            timestamp: new Date().toISOString(),
            engine_temp: 185 + Math.random() * 20,
            oil_pressure: 30 + Math.random() * 10,
            rpm: 1200 + Math.random() * 800,
            speed: 60 + Math.random() * 20,
            fuel_level: 50 + Math.random() * 50,
            latitude: 40.7128 + (Math.random() - 0.5) * 0.1,
            longitude: -74.0060 + (Math.random() - 0.5) * 0.1,
            brake_wear: Math.random() * 100,
            tire_pressure: 30 + Math.random() * 5,
            battery_voltage: 12 + Math.random() * 2,
            driver_score: 70 + Math.random() * 30
          }
        ]
      };

      await axios.post('http://localhost:8000/api/v1/data/telemetry/bulk', sampleData);
      fetchStats();
    } catch (err) {
      console.error('Error generating sample data:', err);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Data Management
      </Typography>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Vehicles
              </Typography>
              <Typography variant="h4">
                {stats?.total_vehicles?.toLocaleString() || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Telemetry Records
              </Typography>
              <Typography variant="h4" color="primary">
                {stats?.total_telemetry_records?.toLocaleString() || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Records (24h)
              </Typography>
              <Typography variant="h4" color="success.main">
                {stats?.recent_telemetry_24h?.toLocaleString() || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Avg Records/Vehicle
              </Typography>
              <Typography variant="h4" color="info.main">
                {stats?.average_records_per_vehicle?.toFixed(0) || 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Data Upload
              </Typography>
              <Box display="flex" gap={2} flexWrap="wrap">
                <Button
                  variant="contained"
                  startIcon={<CloudUpload />}
                  onClick={() => setUploadDialog(true)}
                >
                  Upload CSV Data
                </Button>
                <Button
                  variant="outlined"
                  startIcon={<Assessment />}
                  onClick={generateSampleData}
                >
                  Generate Sample Data
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Vehicle Management
              </Typography>
              <Button
                variant="contained"
                startIcon={<Add />}
                onClick={() => setAddVehicleDialog(true)}
              >
                Add New Vehicle
              </Button>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Data Ingestion Guidelines
              </Typography>
              <Typography variant="body2" paragraph>
                <strong>CSV Format Requirements:</strong>
              </Typography>
              <TableContainer component={Paper} variant="outlined">
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Column</TableCell>
                      <TableCell>Type</TableCell>
                      <TableCell>Description</TableCell>
                      <TableCell>Example</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {[
                      { col: 'vehicle_id', type: 'string', desc: 'Vehicle identifier', example: 'FL-001' },
                      { col: 'timestamp', type: 'datetime', desc: 'Data timestamp', example: '2025-08-18T10:30:00Z' },
                      { col: 'engine_temp', type: 'float', desc: 'Engine temperature (°F)', example: '235.5' },
                      { col: 'oil_pressure', type: 'float', desc: 'Oil pressure (PSI)', example: '28.2' },
                      { col: 'brake_wear', type: 'float', desc: 'Brake wear (%)', example: '65.0' },
                      { col: 'vibration_x', type: 'float', desc: 'Vibration X-axis', example: '4.2' },
                      { col: 'coolant_temp', type: 'float', desc: 'Coolant temperature (°F)', example: '210.0' },
                      { col: 'battery_voltage', type: 'float', desc: 'Battery voltage (V)', example: '12.8' },
                    ].map((row) => (
                      <TableRow key={row.col}>
                        <TableCell><code>{row.col}</code></TableCell>
                        <TableCell><Chip label={row.type} size="small" /></TableCell>
                        <TableCell>{row.desc}</TableCell>
                        <TableCell><code>{row.example}</code></TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Upload Dialog */}
      <Dialog open={uploadDialog} onClose={() => setUploadDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>Upload Telemetry Data</DialogTitle>
        <DialogContent>
          <Box sx={{ mt: 2 }}>
            <input
              type="file"
              accept=".csv"
              onChange={(e) => setSelectedFile(e.target.files[0])}
              style={{ marginBottom: '16px' }}
            />
            {uploadResult && (
              <Alert severity={uploadResult.error ? 'error' : 'success'} sx={{ mt: 2 }}>
                {uploadResult.message}
                {uploadResult.ingested_count && (
                  <div>Ingested: {uploadResult.ingested_count} records</div>
                )}
                {uploadResult.success_rate && (
                  <div>Success Rate: {uploadResult.success_rate}</div>
                )}
              </Alert>
            )}
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setUploadDialog(false)}>Cancel</Button>
          <Button onClick={handleFileUpload} variant="contained" disabled={!selectedFile}>
            Upload
          </Button>
        </DialogActions>
      </Dialog>

      {/* Add Vehicle Dialog */}
      <Dialog open={addVehicleDialog} onClose={() => setAddVehicleDialog(false)}>
        <DialogTitle>Add New Vehicle</DialogTitle>
        <DialogContent>
          <Box sx={{ mt: 2, display: 'flex', flexDirection: 'column', gap: 2 }}>
            <TextField
              label="License Plate"
              value={newVehicle.license_plate}
              onChange={(e) => setNewVehicle({...newVehicle, license_plate: e.target.value})}
              fullWidth
            />
            <TextField
              label="Make"
              value={newVehicle.make}
              onChange={(e) => setNewVehicle({...newVehicle, make: e.target.value})}
              fullWidth
            />
            <TextField
              label="Model"
              value={newVehicle.model}
              onChange={(e) => setNewVehicle({...newVehicle, model: e.target.value})}
              fullWidth
            />
            <TextField
              label="Year"
              type="number"
              value={newVehicle.year}
              onChange={(e) => setNewVehicle({...newVehicle, year: parseInt(e.target.value)})}
              fullWidth
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setAddVehicleDialog(false)}>Cancel</Button>
          <Button onClick={handleAddVehicle} variant="contained">Add Vehicle</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default DataManagement;