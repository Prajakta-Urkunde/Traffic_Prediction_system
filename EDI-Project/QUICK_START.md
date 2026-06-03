# Quick Start Guide

## Prerequisites

- Docker and Docker Compose installed
- Git
- At least 8GB RAM and 20GB free disk space

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <repository-url>
cd intelligent-traffic-system
```

### 2. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit the .env file with your configuration
nano .env
```

### 3. Start the System
```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode
docker-compose up --build -d
```

### 4. Access the Applications

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Grafana Monitoring**: http://localhost:3001 (admin/admin)
- **Jupyter Notebook**: http://localhost:8888
- **Prometheus**: http://localhost:9090

### 5. Initialize the Database
The database will be automatically initialized when you start the system. Sample data will be loaded including:
- Traffic signals at major NYC intersections
- Road network segments
- Sample traffic data

## Development Workflow

### Backend Development
```bash
# Enter backend container
docker-compose exec backend bash

# Install new dependencies
pip install <package>

# Run tests
pytest

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development
```bash
# Enter frontend container
docker-compose exec frontend bash

# Install new dependencies
npm install <package>

# Start development server
npm start
```

### Database Operations
```bash
# Enter PostgreSQL container
docker-compose exec postgres psql -U traffic_user -d traffic_db

# View tables
\dt

# Run queries
SELECT * FROM traffic_data LIMIT 10;
```

## Key Features

### 1. Traffic Monitoring
- Real-time traffic data collection
- Traffic density visualization
- Speed monitoring
- Congestion detection

### 2. Violation Prediction
- AI-powered violation probability prediction
- Hotspot identification
- Risk assessment
- Alert generation

### 3. Signal Control
- Adaptive traffic signal optimization
- Reinforcement learning-based control
- Manual override capabilities
- Performance monitoring

### 4. Analytics Dashboard
- Traffic pattern analysis
- Violation trend tracking
- Weather impact analysis
- Performance metrics

### 5. Simulation Environment
- Traffic flow simulation
- Scenario generation
- Model testing
- Performance evaluation

## API Endpoints

### Traffic Data
- `GET /api/v1/traffic/current` - Get current traffic data
- `POST /api/v1/traffic/report` - Report traffic data
- `GET /api/v1/traffic/heatmap` - Get traffic heatmap

### Predictions
- `POST /api/v1/predictions/violation-probability` - Make prediction
- `GET /api/v1/predictions/hotspots` - Get violation hotspots

### Signal Control
- `GET /api/v1/signals/status` - Get signal status
- `POST /api/v1/signals/optimize` - Optimize signal timing

### Analytics
- `GET /api/v1/analytics/dashboard` - Get dashboard analytics
- `GET /api/v1/analytics/trends` - Get violation trends

## Testing

### Run Backend Tests
```bash
docker-compose exec backend pytest
```

### Run Frontend Tests
```bash
docker-compose exec frontend npm test
```

### Run Simulation
```bash
docker-compose exec backend python simulation/traffic_simulator.py
```

## Monitoring

### Grafana Dashboards
- System Performance
- Traffic Metrics
- API Response Times
- Database Performance

### Prometheus Metrics
- HTTP request counts
- Response times
- Error rates
- Resource usage

## Troubleshooting

### Common Issues

1. **Port Conflicts**: Ensure ports 3000, 8000, 5432, 6379 are available
2. **Memory Issues**: Increase Docker memory allocation to at least 8GB
3. **Database Connection**: Check PostgreSQL container logs
4. **Frontend Build**: Clear node_modules and reinstall dependencies

### Logs
```bash
# View all service logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres
```

### Reset System
```bash
# Stop all services
docker-compose down

# Remove volumes (WARNING: This deletes all data)
docker-compose down -v

# Rebuild and start
docker-compose up --build
```

## Production Deployment

### Environment Variables
Set these in your production `.env`:
- `DEBUG=false`
- `SECRET_KEY=<strong-random-key>`
- `DATABASE_URL=<production-db-url>`
- `REDIS_URL=<production-redis-url>`

### Security
- Change default passwords
- Use HTTPS
- Configure firewall rules
- Enable authentication

### Scaling
- Use Docker Swarm or Kubernetes
- Set up load balancers
- Configure database replication
- Implement caching strategies

## Support

For issues and questions:
1. Check the logs for error messages
2. Review the API documentation at `/docs`
3. Check the monitoring dashboards
4. Review the troubleshooting section above

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.
