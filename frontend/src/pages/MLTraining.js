import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  Alert,
  CircularProgress,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  LinearProgress,
} from '@mui/material';
import {
  PlayArrow,
  Refresh,
  ModelTraining,
  Assessment,
  CloudUpload,
} from '@mui/icons-material';
import axios from 'axios';

const modelTypes = [
  { id: 'engine_failure', name: 'Engine Failure', description: 'Predicts engine component failures' },
  { id: 'transmission_failure', name: 'Transmission Failure', description: 'Predicts transmission issues' },
  { id: 'brake_failure', name: 'Brake Failure', description: 'Predicts brake system failures' },
  { id: 'battery_failure', name: 'Battery Failure', description: 'Predicts battery replacement needs' },
];

function MLTraining() {
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(false);
  const [trainingStatus, setTrainingStatus] = useState({});
  const [confirmDialog, setConfirmDialog] = useState({ open: false, action: null, model: null });

  const mockModels = [
    {
      model_type: 'engine_failure',
      version: '2.0.1',
      accuracy: 0.91,
      last_trained: '2025-08-18T15:30:00Z',
      status: 'active',
      training_samples: 201
    },
    {
      model_type: 'transmission_failure',
      version: '2.0.0',
      accuracy: 0.88,
      last_trained: '2025-08-18T15:25:00Z',
      status: 'active',
      training_samples: 201
    },
    {
      model_type: 'brake_failure',
      version: '2.0.2',
      accuracy: 0.94,
      last_trained: '2025-08-18T15:35:00Z',
      status: 'active',
      training_samples: 201
    },
    {
      model_type: 'battery_failure',
      version: '2.0.0',
      accuracy: 0.89,
      last_trained: '2025-08-18T15:20:00Z',
      status: 'active',
      training_samples: 201
    },
  ];

  useEffect(() => {
    fetchModels();
  }, []);

  const fetchModels = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/v1/ml/models');
      setModels(response.data.models || []);
    } catch (err) {
      console.log('API error:', err.message);
      setModels([]);
    } finally {
      setLoading(false);
    }
  };

  const handleTrainModel = async (modelType) => {
    setTrainingStatus(prev => ({ ...prev, [modelType]: 'training' }));
    
    try {
      await axios.post(`http://localhost:8000/api/v1/ml/train/${modelType}`);
      
      // Simulate training progress
      setTimeout(() => {
        setTrainingStatus(prev => ({ ...prev, [modelType]: 'completed' }));
        fetchModels();
      }, 5000);
      
    } catch (err) {
      console.error('Training error:', err);
      setTrainingStatus(prev => ({ ...prev, [modelType]: 'error' }));
    }
    
    setConfirmDialog({ open: false, action: null, model: null });
  };

  const handleTrainAllModels = async () => {
    try {
      await axios.post('http://localhost:8000/api/v1/ml/train-all');
      
      // Set all models to training status
      const allModels = {};
      modelTypes.forEach(model => {
        allModels[model.id] = 'training';
      });
      setTrainingStatus(allModels);
      
      // Simulate completion
      setTimeout(() => {
        setTrainingStatus({});
        fetchModels();
      }, 10000);
      
    } catch (err) {
      console.error('Training error:', err);
    }
    
    setConfirmDialog({ open: false, action: null, model: null });
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'success';
      case 'training': return 'warning';
      case 'error': return 'error';
      case 'inactive': return 'default';
      default: return 'default';
    }
  };

  const getTrainingStatusColor = (status) => {
    switch (status) {
      case 'training': return 'warning';
      case 'completed': return 'success';
      case 'error': return 'error';
      default: return 'default';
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
        ML Model Training
      </Typography>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Active Models
              </Typography>
              <Typography variant="h4" color="success.main">
                {models.filter(m => m.status === 'active').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Training Models
              </Typography>
              <Typography variant="h4" color="warning.main">
                {models.filter(m => m.status === 'training').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Average Accuracy
              </Typography>
              <Typography variant="h4" color="primary">
                {models.length > 0 ? 
                  `${(models.reduce((acc, m) => acc + (m.accuracy || 0), 0) / models.length * 100).toFixed(1)}%` 
                  : '0%'
                }
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Training Samples
              </Typography>
              <Typography variant="h4" color="info.main">
                {models.length === 0 ? 'Ready' : models.reduce((acc, m) => acc + (m.training_samples || 0), 0).toLocaleString()}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                <Typography variant="h6">
                  Model Status
                </Typography>
                <Box display="flex" gap={1}>
                  <Button
                    variant="contained"
                    startIcon={<ModelTraining />}
                    onClick={() => setConfirmDialog({ 
                      open: true, 
                      action: 'train-all', 
                      model: null 
                    })}
                  >
                    Train All Models
                  </Button>
                  <Button
                    variant="outlined"
                    startIcon={<Refresh />}
                    onClick={fetchModels}
                  >
                    Refresh
                  </Button>
                </Box>
              </Box>

              <TableContainer component={Paper}>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>Model Type</TableCell>
                      <TableCell>Version</TableCell>
                      <TableCell>Accuracy</TableCell>
                      <TableCell>Status</TableCell>
                      <TableCell>Last Trained</TableCell>
                      <TableCell>Training Samples</TableCell>
                      <TableCell>Actions</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {modelTypes.map((modelType) => {
                      const model = models.find(m => m.model_type === modelType.id) || { status: 'not_trained' };
                      const currentTrainingStatus = trainingStatus[modelType.id];
                      
                      return (
                        <TableRow key={modelType.id}>
                          <TableCell>
                            <Box>
                              <Typography variant="subtitle2">
                                {modelType.name}
                              </Typography>
                              <Typography variant="caption" color="textSecondary">
                                {modelType.description}
                              </Typography>
                            </Box>
                          </TableCell>
                          <TableCell>
                            {model.version || 'Not trained'}
                          </TableCell>
                          <TableCell>
                            {model.accuracy ? 
                              `${(model.accuracy * 100).toFixed(1)}%` : 
                              'N/A'
                            }
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={currentTrainingStatus || model.status || 'inactive'}
                              color={getTrainingStatusColor(currentTrainingStatus) || getStatusColor(model.status)}
                              size="small"
                            />
                            {currentTrainingStatus === 'training' && (
                              <LinearProgress sx={{ mt: 1, width: 100 }} />
                            )}
                          </TableCell>
                          <TableCell>
                            {model.last_trained ? 
                              new Date(model.last_trained).toLocaleDateString() : 
                              'Never'
                            }
                          </TableCell>
                          <TableCell>
                            {model.training_samples?.toLocaleString() || '0'}
                          </TableCell>
                          <TableCell>
                            <Button
                              size="small"
                              variant="outlined"
                              startIcon={<PlayArrow />}
                              onClick={() => setConfirmDialog({ 
                                open: true, 
                                action: 'train-single', 
                                model: modelType.id 
                              })}
                              disabled={currentTrainingStatus === 'training'}
                            >
                              {currentTrainingStatus === 'training' ? 'Training...' : 'Train'}
                            </Button>
                          </TableCell>
                        </TableRow>
                      );
                    })}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Training Guidelines
              </Typography>
              <Typography variant="body2" paragraph>
                <strong>Before Training:</strong>
              </Typography>
              <Typography variant="body2" component="div">
                • Ensure sufficient training data (minimum 1000 samples per model)
                <br />
                • Verify data quality and completeness
                <br />
                • Check for balanced failure/non-failure examples
                <br />
                • Review recent telemetry data availability
              </Typography>
              
              <Typography variant="body2" paragraph sx={{ mt: 2 }}>
                <strong>Training Process:</strong>
              </Typography>
              <Typography variant="body2" component="div">
                • Data preprocessing and feature engineering
                <br />
                • Model training with cross-validation
                <br />
                • Performance evaluation and validation
                <br />
                • Model deployment and version management
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Model Performance Metrics
              </Typography>
              {models.map((model) => (
                <Box key={model.model_type} sx={{ mb: 2 }}>
                  <Box display="flex" justifyContent="space-between">
                    <Typography variant="body2">
                      {modelTypes.find(t => t.id === model.model_type)?.name || model.model_type}
                    </Typography>
                    <Typography variant="body2">
                      {model.accuracy ? `${(model.accuracy * 100).toFixed(1)}%` : 'N/A'}
                    </Typography>
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={(model.accuracy || 0) * 100}
                    sx={{ mt: 0.5 }}
                  />
                </Box>
              ))}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Confirmation Dialog */}
      <Dialog open={confirmDialog.open} onClose={() => setConfirmDialog({ open: false, action: null, model: null })}>
        <DialogTitle>
          Confirm Model Training
        </DialogTitle>
        <DialogContent>
          <Typography>
            {confirmDialog.action === 'train-all' 
              ? 'Are you sure you want to train all models? This process may take several minutes.'
              : `Are you sure you want to train the ${modelTypes.find(t => t.id === confirmDialog.model)?.name} model?`
            }
          </Typography>
          <Alert severity="info" sx={{ mt: 2 }}>
            Training will use the latest available data and may temporarily affect system performance.
          </Alert>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConfirmDialog({ open: false, action: null, model: null })}>
            Cancel
          </Button>
          <Button
            onClick={() => {
              if (confirmDialog.action === 'train-all') {
                handleTrainAllModels();
              } else {
                handleTrainModel(confirmDialog.model);
              }
            }}
            variant="contained"
            color="primary"
          >
            Start Training
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default MLTraining;