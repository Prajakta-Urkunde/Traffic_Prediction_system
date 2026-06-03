# Intelligent Traffic Monitoring and Prediction System

## Project Overview

The Intelligent Traffic Monitoring and Prediction System is a smart transportation solution that combines Machine Learning, SUMO Traffic Simulation, FastAPI Backend, PostgreSQL Database, and React Dashboard to analyze traffic conditions, predict congestion levels, and optimize traffic management.
The system supports both:

* Dataset Mode – Traffic analytics using historical Kaggle traffic data.
* Live Simulation Mode – Real-time traffic monitoring using SUMO simulation integrated through TraCI.
  
## Objectives

* Monitor and analyze traffic conditions.
* Predict traffic congestion using Machine Learning.
* Provide real-time traffic analytics.
* Implement adaptive traffic signal optimization.
* Prioritize emergency vehicles in traffic routes.
* Visualize traffic insights through an interactive dashboard.

## System Architecture

Kaggle Dataset          SUMO Traffic Simulator
      |                          |
      |                          |
      v                          v
 Data Processing          TraCI Integration
      |                          |
      +--------------------------+
                   |
                   v
            FastAPI Backend
                   |
                   v
          PostgreSQL Database
                   |
                   v
          React Dashboard UI

## Key Features

### Dataset Analytics

* Historical traffic analysis
* Congestion trend visualization
* Traffic risk prediction
* Analytics dashboard

### Live Traffic Simulation

* Two-intersection SUMO simulator
* Real-time vehicle monitoring
* Live traffic density analysis
* Dynamic traffic updates

### AI-Based Prediction

* Traffic risk classification
* Congestion prediction
* Violation probability analysis
* Intelligent decision support

### Emergency Vehicle Prioritization

* Detects emergency vehicles
* Provides signal priority
* Reduces emergency response delays

### Adaptive Signal Optimization

* Dynamic signal timing
* Congestion-aware traffic control
* Improved traffic flow efficiency
  
## Technology Stack

### Frontend

* React.js
* Tailwind CSS
* Axios
* Recharts

### Backend

* FastAPI
* Python

### Database

* PostgreSQL

### Machine Learning

* Scikit-learn
* Decision Tree Classifier

### Simulation

* SUMO
* TraCI

---

## Project Structure

SEM_4_EDI_traffic_analysis
│
├── EDI-Project
│   ├── frontend_dashboard
│   ├── api_server_light.py
│   ├── fastapi_backend.py
│   └── ...
│
├── traffic-simulator
│   ├── sumo
│   ├── corridor.sumocfg
│   └── ...
│
└── README.md

## Installation

### Clone Repository

git clone https://github.com/github.com/Prajakta-Urkunde/Traffic_Prediction_system.git
cd SEM_4_EDI_traffic_analysis

### Backend Setup

cd EDI-Project
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

### Start Backend

python api_server_light.py

### Frontend Setup

cd frontend_dashboard
npm install
npm start

## Running SUMO Simulation

Open terminal inside:
traffic-simulator

Run:
sumo-gui -c .\sumo\corridor\corridor.sumocfg

Then start the simulation and connect through the dashboard's Live Simulation Mode.

## Machine Learning Workflow

Dataset Collection
        ↓
Data Cleaning
        ↓
Feature Engineering
        ↓
Model Training
        ↓
Prediction Generation
        ↓
Dashboard Visualization

## Live Simulation Workflow

SUMO Simulator
        ↓
TraCI Integration
        ↓
FastAPI Backend
        ↓
Machine Learning Analysis
        ↓
React Dashboard

##  Results

* Successfully integrated SUMO with FastAPI using TraCI.
* Implemented real-time traffic monitoring.
* Developed AI-based congestion prediction.
* Created adaptive signal optimization logic.
* Implemented emergency vehicle prioritization.
* Built an interactive traffic analytics dashboard.
