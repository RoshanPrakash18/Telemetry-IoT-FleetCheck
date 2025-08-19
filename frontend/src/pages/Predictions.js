import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Chip,
  LinearProgress,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  CircularProgress,
} from '@mui/material';
import { Warning, CheckCircle, Error } from '@mui/icons-material';
import axios from 'axios';

const mockPredictions = [
  {
    id: 1,
    vehicleId: 'FL-001',
    component: 'Engine',
    failureProbability: 0.85,
    riskLevel: 'High',
    predictedDate: '2025-09-15',
    daysUntilFailure: 28,
    confidence: 0.92
  },
  {
    id: 2,
    vehicleId: 'FL-002',
    component: 'Brake System',
    failureProbability: 0.65,
    riskLevel: 'Medium',
    predictedDate: '2025-10-02',
    daysUntilFailure: 45,
    confidence: 0.88
  },
  {
    id: 3,
    vehicleId: 'FL-003',
    component: 'Transmission',
    failureProbability: 0.35,
    riskLevel: 'Low',
    predictedDate: '2025-11-20',
    daysUntilFailure: 94,
    confidence: 0.76
  },
  {
    id: 4,
    vehicleId: 'FL-004',
    component: 'Battery',
    failureProbability: 0.92,
    riskLevel: 'Critical',
    predictedDate: '2025-08-25',
    daysUntilFailure: 7,
    confidence: 0.95
  },
];

const getRiskColor = (riskLevel) => {
  switch (riskLevel.toLowerCase()) {
    case 'critical': return 'error';
    case 'high': return 'warning';
    case 'medium': return 'info';
    case 'low': return 'success';
    default: return 'default';
  }
};

const getRiskIcon = (riskLevel) => {
  switch (riskLevel.toLowerCase()) {
    case 'critical': return <Error />;
    case 'high': return <Warning />;
    case 'medium': return <Warning />;
    case 'low': return <CheckCircle />;
    default: return <CheckCircle />;
  }
};

function Predictions() {
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchPredictions = async () => {
      try {
        const response = await axios.get('http://localhost:8000/api/v1/predictions/api/predictions/');
        setPredictions(response.data);
      } catch (err) {
        console.log('Using mock data due to API error:', err.message);
        setPredictions(mockPredictions);
      } finally {
        setLoading(false);
      }
    };

    fetchPredictions();
  }, []);

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="400px">
        <CircularProgress />
      </Box>
    );
  }

  const criticalPredictions = predictions.filter(p => p.riskLevel === 'Critical').length;
  const highRiskPredictions = predictions.filter(p => p.riskLevel === 'High').length;
  const totalPredictions = predictions.length;

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Predictive Maintenance
      </Typography>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Predictions
              </Typography>
              <Typography variant="h4">
                {totalPredictions}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Critical Risk
              </Typography>
              <Typography variant="h4" color="error.main">
                {criticalPredictions}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                High Risk
              </Typography>
              <Typography variant="h4" color="warning.main">
                {highRiskPredictions}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Avg. Confidence
              </Typography>
              <Typography variant="h4" color="info.main">
                {Math.round(predictions.reduce((acc, p) => acc + p.confidence, 0) / predictions.length * 100)}%
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Card>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Failure Predictions
          </Typography>
          <TableContainer component={Paper}>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Vehicle ID</TableCell>
                  <TableCell>Component</TableCell>
                  <TableCell>Risk Level</TableCell>
                  <TableCell>Failure Probability</TableCell>
                  <TableCell>Days Until Failure</TableCell>
                  <TableCell>Predicted Date</TableCell>
                  <TableCell>Confidence</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {predictions.map((prediction) => (
                  <TableRow key={prediction.id}>
                    <TableCell>{prediction.vehicleId}</TableCell>
                    <TableCell>{prediction.component}</TableCell>
                    <TableCell>
                      <Chip
                        icon={getRiskIcon(prediction.riskLevel)}
                        label={prediction.riskLevel}
                        color={getRiskColor(prediction.riskLevel)}
                        size="small"
                      />
                    </TableCell>
                    <TableCell>
                      <Box display="flex" alignItems="center" gap={1}>
                        <LinearProgress
                          variant="determinate"
                          value={prediction.failureProbability * 100}
                          sx={{ width: 100 }}
                          color={getRiskColor(prediction.riskLevel)}
                        />
                        <Typography variant="body2">
                          {Math.round(prediction.failureProbability * 100)}%
                        </Typography>
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Typography
                        color={prediction.daysUntilFailure < 14 ? 'error' : 'textPrimary'}
                      >
                        {prediction.daysUntilFailure} days
                      </Typography>
                    </TableCell>
                    <TableCell>{prediction.predictedDate}</TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {Math.round(prediction.confidence * 100)}%
                      </Typography>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>

      <Grid container spacing={3} sx={{ mt: 2 }}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Immediate Actions Required
              </Typography>
              {predictions
                .filter(p => p.daysUntilFailure < 14)
                .map(p => (
                  <Box key={p.id} sx={{ mb: 1 }}>
                    <Typography variant="body2" color="error">
                      • {p.vehicleId} - {p.component} requires immediate attention ({p.daysUntilFailure} days)
                    </Typography>
                  </Box>
                ))}
              {predictions.filter(p => p.daysUntilFailure < 14).length === 0 && (
                <Typography variant="body2" color="success.main">
                  No immediate actions required
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Maintenance Schedule
              </Typography>
              <Typography variant="body2">
                • Schedule brake inspection for FL-002 (45 days)
              </Typography>
              <Typography variant="body2">
                • Plan transmission service for FL-003 (94 days)
              </Typography>
              <Typography variant="body2">
                • Order replacement battery for FL-004 (7 days)
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Predictions;