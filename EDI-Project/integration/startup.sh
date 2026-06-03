#!/bin/bash
# Traffic Prediction System Startup Script

echo "🚦 Starting Traffic Prediction System..."

# Create necessary directories
mkdir -p data_generation/output
mkdir -p data_processing/output
mkdir -p ml_models
mkdir -p heatmap_generator/output
mkdir -p alert_system/logs
mkdir -p alert_system/exports
mkdir -p integration/output
mkdir -p integration/logs
mkdir -p simulation/logs
mkdir -p simulation/data
mkdir -p backend/logs

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install Python3 first."
    exit 1
fi

# Check Node.js installation
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js first."
    exit 1
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r integration/requirements.txt

# Install Node.js dependencies
echo "📦 Installing Node.js dependencies..."
cd frontend_dashboard
npm install
cd ..

# Step 1: Start Backend API Server
echo "🌐 Step 1: Starting Backend API Server..."
cd backend
python main.py &
BACKEND_PID=$!
cd ..
echo "   Backend API server started (PID: $BACKEND_PID)"
echo "   API docs available at: http://localhost:8000/docs"

# Wait for backend to start
sleep 5

# Step 2: Run Integration Workflow
echo "🔄 Step 2: Running Integration Workflow..."
cd integration
python integration_workflow.py &
INTEGRATION_PID=$!
cd ..
echo "   Integration workflow started (PID: $INTEGRATION_PID)"

# Step 3: Start Frontend Dashboard
echo "🖥️ Step 3: Starting Frontend Dashboard..."
cd frontend_dashboard
npm start &
FRONTEND_PID=$!
cd ..
echo "   Frontend dashboard started (PID: $FRONTEND_PID)"

# Step 4: Start Simulation Loop (optional)
echo "🔄 Step 4: Starting Simulation Loop..."
cd simulation
python simulation_loop.py &
SIMULATION_PID=$!
cd ..
echo "   Simulation loop started (PID: $SIMULATION_PID)"

echo ""
echo "✅ System startup completed!"
echo ""
echo "📊 Access the system:"
echo "   Frontend Dashboard: http://localhost:3000"
echo "   API Documentation: http://localhost:8000/docs"
echo "   API Health Check: http://localhost:8000/health"
echo ""
echo "🔧 System Status:"
echo "   Backend API: Running (PID: $BACKEND_PID)"
echo "   Integration Workflow: Running (PID: $INTEGRATION_PID)"
echo "   Frontend Dashboard: Running (PID: $FRONTEND_PID)"
echo "   Simulation Loop: Running (PID: $SIMULATION_PID)"
echo ""
echo "🛑 To stop the system:"
echo "   kill $BACKEND_PID $INTEGRATION_PID $FRONTEND_PID $SIMULATION_PID"
echo ""
echo "📊 Monitor logs:"
echo "   Backend: tail -f backend/logs/app.log"
echo "   Integration: tail -f integration/logs/orchestrator.log"
echo "   Simulation: tail -f simulation/logs/simulation.log"
echo "   Alerts: tail -f alert_system/logs/alerts.log"

# Wait for user input to stop
echo ""
echo "Press Ctrl+C to stop the system..."

# Trap Ctrl+C to clean up
trap 'echo ""; echo "🛑 Stopping system..."; kill $BACKEND_PID $INTEGRATION_PID $FRONTEND_PID $SIMULATION_PID 2>/dev/null; echo "✅ System stopped"; exit 0' INT

# Keep script running
while true; do
    sleep 1
done
