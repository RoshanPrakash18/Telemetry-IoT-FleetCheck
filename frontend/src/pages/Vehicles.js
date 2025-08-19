import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  CircularProgress,
} from '@mui/material';
import { Visibility, DirectionsCar } from '@mui/icons-material';
import axios from 'axios';

const mockVehicles = [
  { id: 'FL-001', name: 'Fleet Truck 001', status: 'active', location: 'Route 95', lastUpdate: '2 min ago', health: 'Good' },
  { id: 'FL-002', name: 'Fleet Truck 002', status: 'maintenance', location: 'Depot A', lastUpdate: '1 hour ago', health: 'Warning' },
  { id: 'FL-003', name: 'Fleet Truck 003', status: 'active', location: 'Route 101', lastUpdate: '5 min ago', health: 'Good' },
  { id: 'FL-004', name: 'Fleet Truck 004', status: 'inactive', location: 'Depot B', lastUpdate: '3 hours ago', health: 'Critical' },
  { id: 'FL-005', name: 'Fleet Truck 005', status: 'active', location: 'Route 66', lastUpdate: '1 min ago', health: 'Excellent' },
];

const getStatusColor = (status) => {
  switch (status) {
    case 'active': return 'success';
    case 'maintenance': return 'warning';
    case 'inactive': return 'error';
    default: return 'default';
  }
};

const getHealthColor = (health) => {
  switch (health) {
    case 'Excellent': return 'success';
    case 'Good': return 'info';
    case 'Warning': return 'warning';
    case 'Critical': return 'error';
    default: return 'default';
  }
};

function VehicleDetailDialog({ vehicle, open, onClose }) {
  if (!vehicle) return null;

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>
        <Box display="flex" alignItems="center" gap={1}>
          <DirectionsCar />
          {vehicle.name} Details
        </Box>
      </DialogTitle>
      <DialogContent>
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <Typography variant="h6">Vehicle Information</Typography>
            <Typography>ID: {vehicle.id}</Typography>
            <Typography>Status: <Chip label={vehicle.status} color={getStatusColor(vehicle.status)} size="small" /></Typography>
            <Typography>Health: <Chip label={vehicle.health} color={getHealthColor(vehicle.health)} size="small" /></Typography>
            <Typography>Location: {vehicle.location}</Typography>
            <Typography>Last Update: {vehicle.lastUpdate}</Typography>
          </Grid>
          <Grid item xs={12} md={6}>
            <Typography variant="h6">Telemetry Data</Typography>
            <Typography>Engine Temperature: 185°F</Typography>
            <Typography>Oil Pressure: 35 PSI</Typography>
            <Typography>RPM: 1,450</Typography>
            <Typography>Speed: 65 mph</Typography>
            <Typography>Fuel Level: 78%</Typography>
          </Grid>
        </Grid>
      </DialogContent>
    </Dialog>
  );
}

function Vehicles() {
  const [vehicles, setVehicles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedVehicle, setSelectedVehicle] = useState(null);
  const [dialogOpen, setDialogOpen] = useState(false);

  useEffect(() => {
    const fetchVehicles = async () => {
      try {
        const response = await axios.get('http://localhost:8000/api/v1/vehicles/');
        setVehicles(response.data);
      } catch (err) {
        console.log('Using mock data due to API error:', err.message);
        setVehicles(mockVehicles);
      } finally {
        setLoading(false);
      }
    };

    fetchVehicles();
  }, []);

  const handleViewDetails = (vehicle) => {
    setSelectedVehicle(vehicle);
    setDialogOpen(true);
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
        Vehicle Fleet Management
      </Typography>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Vehicles
              </Typography>
              <Typography variant="h4">
                {vehicles.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Active
              </Typography>
              <Typography variant="h4" color="success.main">
                {vehicles.filter(v => v.status === 'active').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Maintenance
              </Typography>
              <Typography variant="h4" color="warning.main">
                {vehicles.filter(v => v.status === 'maintenance').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Inactive
              </Typography>
              <Typography variant="h4" color="error.main">
                {vehicles.filter(v => v.status === 'inactive').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Vehicle List
          </Typography>
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Vehicle ID</TableCell>
                  <TableCell>Name</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Health</TableCell>
                  <TableCell>Location</TableCell>
                  <TableCell>Last Update</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {vehicles.map((vehicle) => (
                  <TableRow key={vehicle.id}>
                    <TableCell>{vehicle.id}</TableCell>
                    <TableCell>{vehicle.name}</TableCell>
                    <TableCell>
                      <Chip 
                        label={vehicle.status} 
                        color={getStatusColor(vehicle.status)} 
                        size="small" 
                      />
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={vehicle.health} 
                        color={getHealthColor(vehicle.health)} 
                        size="small" 
                      />
                    </TableCell>
                    <TableCell>{vehicle.location}</TableCell>
                    <TableCell>{vehicle.lastUpdate}</TableCell>
                    <TableCell>
                      <IconButton 
                        onClick={() => handleViewDetails(vehicle)}
                        color="primary"
                      >
                        <Visibility />
                      </IconButton>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      <VehicleDetailDialog
        vehicle={selectedVehicle}
        open={dialogOpen}
        onClose={() => setDialogOpen(false)}
      />
    </Box>
  );
}

export default Vehicles;