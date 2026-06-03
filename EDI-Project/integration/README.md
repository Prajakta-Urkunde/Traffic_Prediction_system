# Traffic Prediction System Integration

This document provides instructions for running the complete Intelligent Urban Traffic Violation Prediction & Prevention Platform locally.

## 🚦 System Overview

The system integrates multiple components into a unified workflow:

```
Data Generation → Feature Processing → Prediction → Heatmap → Signal Optimization → Alerts
```

## 📁 Project Structure

```
EDI-Project/
├── data_generation/          # Traffic data simulator
├── data_processing/          # ML data pipeline
├── ml_models/               # Violation prediction models
├── road_network/            # Graph-based road network
├── reinforcement_learning/  # Signal optimization
├── heatmap_generator/       # Risk visualization
├── alert_system/           # Alert management
├── simulation/             # Continuous simulation
├── backend/                # FastAPI server
├── frontend_dashboard/     # React dashboard
└── integration/            # System orchestration
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+**
- **Node.js 16+**
- **PostgreSQL 13+** (optional, for database features)
- **Redis 6+** (optional, for caching)

### Option 1: Manual Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd EDI-Project
```

2. **Install Python dependencies**
```bash
pip install -r integration/requirements.txt
```

3. **Install Node.js dependencies**
```bash
cd frontend_dashboard
npm install
cd ..
```

4. **Create necessary directories**
```bash
mkdir -p data_generation/output
mkdir -p data_processing/output
mkdir -p ml_models
mkdir -p heatmap_generator/output
mkdir -p alert_system/logs
mkdir -p integration/output
mkdir -p simulation/logs
```

5. **Run the startup script**
```bash
chmod +x integration/startup.sh
./integration/startup.sh
```

### Option 2: Docker Setup

1. **Build and run with Docker Compose**
```bash
cd integration
docker-compose up -d
```

2. **Check service status**
```bash
docker-compose ps
```

## 🌐 Access Points

Once started, you can access:

- **Frontend Dashboard**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health
- **Grafana Monitoring**: http://localhost:3001 (admin/admin)
- **Prometheus Metrics**: http://localhost:9090

## 🔄 Workflow Components

### 1. Data Generation
- Simulates realistic traffic data
- Includes weather conditions and special events
- Outputs to CSV format

### 2. Feature Processing
- Cleans and preprocesses traffic data
- Engineering features for ML models
- Splits data for training/testing

### 3. Prediction
- Trains ML models for violation prediction
- Supports multiple algorithms (Random Forest, LSTM, XGBoost)
- Real-time probability predictions

### 4. Heatmap Generation
- Creates violation risk heatmaps
- Supports multiple visualization formats
- Interactive map displays

### 5. Signal Optimization
- Reinforcement learning for traffic signals
- Q-learning agent training
- Adaptive signal timing

### 6. Alert System
- Multi-channel alert notifications
- Threshold-based alerting
- Escalation procedures

## 📊 API Endpoints

### Core Endpoints

- `GET /traffic-data` - Get current traffic data
- `GET /violation-risk` - Get violation probabilities
- `GET /heatmap` - Get heatmap data
- `POST /optimize-signal` - Trigger signal optimization
- `GET /intersections` - List all intersections
- `GET /system/stats` - System statistics

### Alert Endpoints

- `GET /alerts` - Get active alerts
- `POST /alerts/acknowledge` - Acknowledge alert
- `POST /alerts/resolve` - Resolve alert
- `GET /alerts/history` - Alert history

### Optimization Endpoints

- `POST /optimize-signal` - Start optimization
- `GET /optimize-signal/{id}` - Get optimization status
- `GET /optimize-signal/history` - Optimization history

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```bash
# Database Configuration
DATABASE_URL=postgresql://traffic_user:traffic_pass@localhost:5432/traffic_db
REDIS_URL=redis://localhost:6379

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000

# Alert Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
ALERT_EMAILS=admin@example.com,traffic@example.com

# ML Configuration
MODEL_TYPE=random_forest
RETRAIN_INTERVAL=24
PREDICTION_BATCH_SIZE=100

# Simulation Configuration
SIMULATION_INTERVAL=300
MAX_SIMULATION_CYCLES=1000
```

### System Configuration

Edit `integration/integration_workflow.py` to customize:

- Alert thresholds
- Optimization parameters
- Data generation settings
- Visualization options

## 📈 Monitoring

### Logs

- **Backend**: `backend/logs/app.log`
- **Integration**: `integration/logs/orchestrator.log`
- **Simulation**: `simulation/logs/simulation.log`
- **Alerts**: `alert_system/logs/alerts.log`

### Metrics

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001

Key metrics to monitor:
- Workflow success rate
- Average processing time
- Alert frequency
- Prediction accuracy
- System resource usage

## 🧪 Testing

### Run Tests

```bash
# Backend tests
cd backend
pytest

# Integration tests
cd integration
python -m pytest tests/

# Frontend tests
cd frontend_dashboard
npm test
```

### Load Testing

```bash
# Install locust
pip install locust

# Run load test
cd integration
locust -f load_test.py --host=http://localhost:8000
```

## 🚀 Deployment

### Development

```bash
# Start all services
./integration/startup.sh
```

### Production

```bash
# Build Docker images
docker-compose build

# Deploy with production config
docker-compose -f docker-compose.prod.yml up -d
```

### Kubernetes

```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/
```

## 🔍 Troubleshooting

### Common Issues

1. **Port conflicts**
   - Check if ports 3000, 8000, 5432, 6379 are available
   - Modify ports in configuration files if needed

2. **Memory issues**
   - Increase system RAM or reduce batch sizes
   - Monitor memory usage with `htop`

3. **Database connection**
   - Ensure PostgreSQL is running
   - Check connection string in environment variables

4. **Missing dependencies**
   - Run `pip install -r integration/requirements.txt`
   - Run `npm install` in frontend directory

### Debug Mode

Enable debug logging:

```bash
export LOG_LEVEL=DEBUG
./integration/startup.sh
```

### Health Checks

```bash
# Check API health
curl http://localhost:8000/health

# Check database connection
curl http://localhost:8000/system/stats

# Check Redis connection
redis-cli ping
```

## 📚 API Usage Examples

### Get Traffic Data

```bash
curl "http://localhost:8000/traffic-data?limit=10"
```

### Get Violation Risk

```bash
curl "http://localhost:8000/violation-risk?risk_threshold=0.7"
```

### Optimize Signal

```bash
curl -X POST "http://localhost:8000/optimize-signal" \
  -H "Content-Type: application/json" \
  -d '{
    "intersection_id": "INT_001",
    "optimization_episodes": 100,
    "traffic_scenario": "normal"
  }'
```

### Get Heatmap Data

```bash
curl "http://localhost:8000/heatmap?grid_size=50&color_scheme=viridis"
```

## 🔄 Continuous Integration

### GitHub Actions

The system includes CI/CD pipelines for:

- Automated testing
- Code quality checks
- Docker image building
- Deployment automation

### Local CI

```bash
# Run pre-commit hooks
pre-commit run --all-files

# Run full test suite
./integration/run_tests.sh
```

## 📊 Performance Optimization

### Database Optimization

- Use connection pooling
- Implement proper indexing
- Regular maintenance tasks

### API Optimization

- Enable caching with Redis
- Use async processing
- Implement rate limiting

### ML Optimization

- Use model quantization
- Implement batch predictions
- Cache model predictions

## 🔐 Security

### Authentication

- JWT token-based authentication
- API key management
- Role-based access control

### Data Protection

- Encrypt sensitive data
- Use HTTPS in production
- Implement input validation

### Network Security

- Firewall configuration
- VPN access for admin
- Regular security updates

## 📞 Support

### Documentation

- **API Docs**: http://localhost:8000/docs
- **Component Docs**: See individual module READMEs
- **Architecture**: See `docs/architecture.md`

### Getting Help

1. Check logs for error messages
2. Review troubleshooting section
3. Check GitHub issues
4. Contact development team

## 🔄 Updates

### System Updates

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r integration/requirements.txt --upgrade
npm update

# Restart services
./integration/startup.sh
```

### Model Updates

```bash
# Retrain models
cd ml_models
python train_model.py

# Update integration
cd ../integration
python integration_workflow.py
```

## 📈 Scaling

### Horizontal Scaling

- Use Docker Swarm or Kubernetes
- Load balance across multiple instances
- Implement service discovery

### Vertical Scaling

- Increase CPU/RAM resources
- Use GPU for ML training
- Optimize database performance

---

## 🎯 Next Steps

1. **Explore the Dashboard**: Navigate to http://localhost:3000
2. **Monitor System**: Check Grafana at http://localhost:3001
3. **Test APIs**: Use the Swagger docs at http://localhost:8000/docs
4. **Customize Configuration**: Modify settings in `.env` file
5. **Add Custom Components**: Extend the workflow as needed

For detailed information about each component, see the individual module README files.
