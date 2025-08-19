import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Chip,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  CircularProgress,
  Alert,
} from '@mui/material';
import {
  Warning,
  Error,
  Info,
  CheckCircle,
  Visibility,
  Close,
} from '@mui/icons-material';
import axios from 'axios';

const mockAlerts = [
  {
    id: 1,
    vehicleId: 'FL-004',
    severity: 'critical',
    title: 'Battery Voltage Critical',
    message: 'Battery voltage has dropped below safe operating levels',
    timestamp: '2025-08-18T10:30:00Z',
    status: 'active',
    component: 'Battery System'
  },
  {
    id: 2,
    vehicleId: 'FL-001',
    severity: 'high',
    title: 'Engine Temperature High',
    message: 'Engine temperature exceeding normal operating range',
    timestamp: '2025-08-18T09:15:00Z',
    status: 'active',
    component: 'Engine'
  },
  {
    id: 3,
    vehicleId: 'FL-002',
    severity: 'medium',
    title: 'Brake Wear Warning',
    message: 'Brake pads showing signs of wear, schedule maintenance',
    timestamp: '2025-08-18T08:45:00Z',
    status: 'acknowledged',
    component: 'Brake System'
  },
  {
    id: 4,
    vehicleId: 'FL-003',
    severity: 'low',
    title: 'Tire Pressure Low',
    message: 'Front left tire pressure below recommended level',
    timestamp: '2025-08-18T07:20:00Z',
    status: 'resolved',
    component: 'Tire System'
  },
  {
    id: 5,
    vehicleId: 'FL-005',
    severity: 'info',
    title: 'Scheduled Maintenance Due',
    message: 'Regular maintenance service is due in 3 days',
    timestamp: '2025-08-18T06:00:00Z',
    status: 'active',
    component: 'General'
  },
];

const getSeverityColor = (severity) => {
  switch (severity) {
    case 'critical': return 'error';
    case 'high': return 'warning';
    case 'medium': return 'info';
    case 'low': return 'success';
    case 'info': return 'default';
    default: return 'default';
  }
};

const getSeverityIcon = (severity) => {
  switch (severity) {
    case 'critical': return <Error color="error" />;
    case 'high': return <Warning color="warning" />;
    case 'medium': return <Info color="info" />;
    case 'low': return <CheckCircle color="success" />;
    case 'info': return <Info />;
    default: return <Info />;
  }
};

const getStatusColor = (status) => {
  switch (status) {
    case 'active': return 'error';
    case 'acknowledged': return 'warning';
    case 'resolved': return 'success';
    default: return 'default';
  }
};

function AlertDetailDialog({ alert, open, onClose, onAcknowledge, onResolve }) {
  if (!alert) return null;

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>
        <Box display="flex" alignItems="center" gap={1}>
          {getSeverityIcon(alert.severity)}
          Alert Details - {alert.title}
        </Box>
      </DialogTitle>
      <DialogContent>
        <Grid container spacing={2}>
          <Grid item xs={12}>
            <Typography variant="h6">Alert Information</Typography>
            <Typography><strong>Vehicle ID:</strong> {alert.vehicleId}</Typography>
            <Typography><strong>Component:</strong> {alert.component}</Typography>
            <Typography><strong>Severity:</strong> 
              <Chip 
                label={alert.severity} 
                color={getSeverityColor(alert.severity)} 
                size="small" 
                sx={{ ml: 1 }}
              />
            </Typography>
            <Typography><strong>Status:</strong> 
              <Chip 
                label={alert.status} 
                color={getStatusColor(alert.status)} 
                size="small" 
                sx={{ ml: 1 }}
              />
            </Typography>
            <Typography><strong>Timestamp:</strong> {new Date(alert.timestamp).toLocaleString()}</Typography>
          </Grid>
          <Grid item xs={12}>
            <Typography variant="h6">Description</Typography>
            <Typography>{alert.message}</Typography>
          </Grid>
        </Grid>
      </DialogContent>
      <DialogActions>
        {alert.status === 'active' && (
          <>
            <Button onClick={() => onAcknowledge(alert.id)} color="warning">
              Acknowledge
            </Button>
            <Button onClick={() => onResolve(alert.id)} color="success">
              Resolve
            </Button>
          </>
        )}
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
}

function Alerts() {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [dialogOpen, setDialogOpen] = useState(false);

  useEffect(() => {
    const fetchAlerts = async () => {
      try {
        const response = await axios.get('http://localhost:8000/api/v1/alerts');
        setAlerts(response.data);
      } catch (err) {
        console.log('Using mock data due to API error:', err.message);
        setAlerts(mockAlerts);
      } finally {
        setLoading(false);
      }
    };

    fetchAlerts();
  }, []);

  const handleViewDetails = (alert) => {
    setSelectedAlert(alert);
    setDialogOpen(true);
  };

  const handleAcknowledge = (alertId) => {
    setAlerts(alerts.map(alert => 
      alert.id === alertId ? { ...alert, status: 'acknowledged' } : alert
    ));
    setDialogOpen(false);
  };

  const handleResolve = (alertId) => {
    setAlerts(alerts.map(alert => 
      alert.id === alertId ? { ...alert, status: 'resolved' } : alert
    ));
    setDialogOpen(false);
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  const activeAlerts = alerts.filter(a => a.status === 'active');
  const criticalAlerts = alerts.filter(a => a.severity === 'critical');
  const acknowledgedAlerts = alerts.filter(a => a.status === 'acknowledged');

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Alert Management
      </Typography>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Alerts
              </Typography>
              <Typography variant="h4">
                {alerts.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Active Alerts
              </Typography>
              <Typography variant="h4" color="error.main">
                {activeAlerts.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Critical Alerts
              </Typography>
              <Typography variant="h4" color="error.main">
                {criticalAlerts.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Acknowledged
              </Typography>
              <Typography variant="h4" color="warning.main">
                {acknowledgedAlerts.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {criticalAlerts.length > 0 && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {criticalAlerts.length} critical alert(s) require immediate attention!
        </Alert>
      )}

      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recent Alerts
              </Typography>
              <List>
                {alerts.map((alert) => (
                  <ListItem
                    key={alert.id}
                    secondaryAction={
                      <IconButton 
                        edge="end" 
                        onClick={() => handleViewDetails(alert)}
                        color="primary"
                      >
                        <Visibility />
                      </IconButton>
                    }
                  >
                    <ListItemIcon>
                      {getSeverityIcon(alert.severity)}
                    </ListItemIcon>
                    <ListItemText
                      primary={
                        <Box display="flex" alignItems="center" gap={1}>
                          <Typography variant="subtitle1">
                            {alert.title}
                          </Typography>
                          <Chip 
                            label={alert.severity} 
                            color={getSeverityColor(alert.severity)} 
                            size="small" 
                          />
                          <Chip 
                            label={alert.status} 
                            color={getStatusColor(alert.status)} 
                            size="small" 
                          />
                        </Box>
                      }
                      secondary={
                        <Box>
                          <Typography variant="body2" color="textSecondary">
                            {alert.vehicleId} - {alert.component}
                          </Typography>
                          <Typography variant="body2" color="textSecondary">
                            {new Date(alert.timestamp).toLocaleString()}
                          </Typography>
                        </Box>
                      }
                    />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Alert Summary
              </Typography>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="error">
                  Critical: {alerts.filter(a => a.severity === 'critical').length}
                </Typography>
                <Typography variant="body2" color="warning.main">
                  High: {alerts.filter(a => a.severity === 'high').length}
                </Typography>
                <Typography variant="body2" color="info.main">
                  Medium: {alerts.filter(a => a.severity === 'medium').length}
                </Typography>
                <Typography variant="body2" color="success.main">
                  Low: {alerts.filter(a => a.severity === 'low').length}
                </Typography>
              </Box>
              <Typography variant="h6" gutterBottom>
                Quick Actions
              </Typography>
              <Typography variant="body2">
                • Review critical alerts immediately
              </Typography>
              <Typography variant="body2">
                • Schedule maintenance for high-priority items
              </Typography>
              <Typography variant="body2">
                • Update alert acknowledgment status
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <AlertDetailDialog
        alert={selectedAlert}
        open={dialogOpen}
        onClose={() => setDialogOpen(false)}
        onAcknowledge={handleAcknowledge}
        onResolve={handleResolve}
      />
    </Box>
  );
}

export default Alerts;