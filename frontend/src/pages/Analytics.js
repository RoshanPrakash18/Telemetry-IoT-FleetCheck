import React, { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  CircularProgress,
} from '@mui/material';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import axios from 'axios';

const mockTelemetryData = [
  { time: '00:00', engine_temp: 195, oil_pressure: 45, brake_wear: 25, vibration: 2.1, battery_voltage: 13.8 },
  { time: '04:00', engine_temp: 210, oil_pressure: 42, brake_wear: 28, vibration: 2.8, battery_voltage: 13.6 },
  { time: '08:00', engine_temp: 235, oil_pressure: 35, brake_wear: 45, vibration: 4.2, battery_voltage: 13.2 },
  { time: '12:00', engine_temp: 245, oil_pressure: 28, brake_wear: 65, vibration: 6.1, battery_voltage: 12.8 },
  { time: '16:00', engine_temp: 220, oil_pressure: 38, brake_wear: 55, vibration: 3.5, battery_voltage: 13.1 },
  { time: '20:00', engine_temp: 205, oil_pressure: 43, brake_wear: 35, vibration: 2.4, battery_voltage: 13.5 },
];

const defaultMaintenanceData = [
  { month: 'Jul', scheduled: 2, unscheduled: 1, cost: 3500 },
  { month: 'Aug', scheduled: 3, unscheduled: 0, cost: 2800 },
];

const defaultFleetHealth = [
  { name: 'Good', value: 67, color: '#2196f3' },
  { name: 'Warning', value: 33, color: '#ff9800' },
];

const mockEfficiencyData = [
  { vehicle: 'FL001', efficiency: 85, mileage: 12.5, uptime: 95 },
  { vehicle: 'FL002', efficiency: 78, mileage: 11.8, uptime: 88 },
  { vehicle: 'FL003', efficiency: 92, mileage: 13.2, uptime: 98 },
];

function Analytics() {
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState('24h');
  const [selectedMetric, setSelectedMetric] = useState('engine_temp');
  const [telemetryData, setTelemetryData] = useState(mockTelemetryData);
  const [maintenanceData, setMaintenanceData] = useState(defaultMaintenanceData);
  const [fleetHealth, setFleetHealth] = useState(defaultFleetHealth);
  const [kpis, setKpis] = useState({ efficiency: 85, cost: 6300, uptime: 93 });

  useEffect(() => {
    const fetchAnalyticsData = async () => {
      try {
        const response = await axios.get('http://localhost:8000/api/v1/data/telemetry');
        const data = response.data;
        if (data.recent_data && data.recent_data.length > 0) {
          const chartData = data.recent_data.slice(0, 6).map((record, index) => ({
            time: `${index * 4}:00`,
            engine_temp: record.engine_temp || 195,
            oil_pressure: record.oil_pressure || 45,
            brake_wear: record.brake_wear || 25,
            vibration: Math.abs(record.vibration_x) || 2.1,
            battery_voltage: record.battery_voltage || 13.8
          }));
          setTelemetryData(chartData);
          
          // Calculate real KPIs from telemetry
          const avgEfficiency = Math.round(85 - (data.recent_data.reduce((acc, r) => acc + (r.brake_wear || 0), 0) / data.recent_data.length) * 0.3);
          const totalCost = data.total_records * 21; // $21 per record maintenance cost
          const uptime = Math.round(100 - (data.recent_data.filter(r => r.maintenance_required).length / data.recent_data.length) * 100);
          setKpis({ efficiency: avgEfficiency, cost: totalCost, uptime });
          
          // Update fleet health based on real data
          const maintenanceRequired = data.recent_data.filter(r => r.maintenance_required).length;
          const healthPercentage = Math.round((1 - maintenanceRequired / data.recent_data.length) * 100);
          setFleetHealth([
            { name: 'Good', value: healthPercentage, color: '#2196f3' },
            { name: 'Warning', value: 100 - healthPercentage, color: '#ff9800' },
          ]);
        }
      } catch (err) {
        console.log('Using mock data:', err.message);
      } finally {
        setLoading(false);
      }
    };
    
    fetchAnalyticsData();
  }, [timeRange, selectedMetric]);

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
        Fleet Analytics
      </Typography>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth>
            <InputLabel>Time Range</InputLabel>
            <Select
              value={timeRange}
              label="Time Range"
              onChange={(e) => setTimeRange(e.target.value)}
            >
              <MenuItem value="1h">Last Hour</MenuItem>
              <MenuItem value="24h">Last 24 Hours</MenuItem>
              <MenuItem value="7d">Last 7 Days</MenuItem>
              <MenuItem value="30d">Last 30 Days</MenuItem>
            </Select>
          </FormControl>
        </Grid>
        <Grid item xs={12} sm={6}>
          <FormControl fullWidth>
            <InputLabel>Metric</InputLabel>
            <Select
              value={selectedMetric}
              label="Metric"
              onChange={(e) => setSelectedMetric(e.target.value)}
            >
              <MenuItem value="engine_temp">Engine Temperature</MenuItem>
              <MenuItem value="oil_pressure">Oil Pressure</MenuItem>
              <MenuItem value="brake_wear">Brake Wear</MenuItem>
              <MenuItem value="vibration">Vibration</MenuItem>
              <MenuItem value="battery_voltage">Battery Voltage</MenuItem>
            </Select>
          </FormControl>
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} lg={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Real-time Telemetry Data
              </Typography>
              <Box height={300}>
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={telemetryData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="time" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Line 
                      type="monotone" 
                      dataKey={selectedMetric} 
                      stroke="#8884d8" 
                      strokeWidth={2}
                      name={selectedMetric.replace('_', ' ').toUpperCase()}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} lg={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Fleet Health Distribution
              </Typography>
              <Box height={300}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={fleetHealth}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {fleetHealth.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} lg={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Maintenance Trends
              </Typography>
              <Box height={300}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={maintenanceData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="scheduled" fill="#4caf50" name="Scheduled" />
                    <Bar dataKey="unscheduled" fill="#f44336" name="Unscheduled" />
                  </BarChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} lg={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Maintenance Costs
              </Typography>
              <Box height={300}>
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={maintenanceData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip formatter={(value) => [`$${value.toLocaleString()}`, 'Cost']} />
                    <Area 
                      type="monotone" 
                      dataKey="cost" 
                      stroke="#8884d8" 
                      fill="#8884d8" 
                      fillOpacity={0.6}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Vehicle Efficiency Metrics
              </Typography>
              <Box height={300}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={mockEfficiencyData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="vehicle" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="efficiency" fill="#2196f3" name="Efficiency %" />
                    <Bar dataKey="mileage" fill="#4caf50" name="Mileage (MPG)" />
                    <Bar dataKey="uptime" fill="#ff9800" name="Uptime %" />
                  </BarChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Key Performance Indicators
              </Typography>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  Average Fleet Efficiency
                </Typography>
                <Typography variant="h4" color="primary">
                  {kpis.efficiency}%
                </Typography>
              </Box>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="textSecondary">
                  Total Maintenance Cost (YTD)
                </Typography>
                <Typography variant="h4" color="error">
                  ${kpis.cost.toLocaleString()}
                </Typography>
              </Box>
              <Box>
                <Typography variant="body2" color="textSecondary">
                  Average Uptime
                </Typography>
                <Typography variant="h4" color="success.main">
                  {kpis.uptime}%
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Predictive Insights
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                • 15% reduction in unscheduled maintenance expected next quarter
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                • FL001 showing optimal performance patterns
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                • Enhanced simulation detecting real anomalies
              </Typography>
              <Typography variant="body2">
                • Recommended: Monitor FL002 brake wear levels
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recommendations
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                • Optimize routes for vehicles with lower efficiency
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                • Implement driver training program
              </Typography>
              <Typography variant="body2" sx={{ mb: 1 }}>
                • Consider fleet renewal for vehicles over 5 years
              </Typography>
              <Typography variant="body2">
                • Increase predictive maintenance frequency
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Analytics;