-- Initialize PostgreSQL database with PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_traffic_data_timestamp ON traffic_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_traffic_data_location ON traffic_data(location);
CREATE INDEX IF NOT EXISTS idx_traffic_data_coords ON traffic_data USING GIST(ST_Point(longitude, latitude));

CREATE INDEX IF NOT EXISTS idx_traffic_violations_timestamp ON traffic_violations(timestamp);
CREATE INDEX IF NOT EXISTS idx_traffic_violations_location ON traffic_violations(location);
CREATE INDEX IF NOT EXISTS idx_traffic_violations_type ON traffic_violations(violation_type);
CREATE INDEX IF NOT EXISTS idx_traffic_violations_coords ON traffic_violations USING GIST(ST_Point(longitude, latitude));

CREATE INDEX IF NOT EXISTS idx_traffic_signals_intersection ON traffic_signals(intersection_id);
CREATE INDEX IF NOT EXISTS idx_traffic_signals_location ON traffic_signals(location);
CREATE INDEX IF NOT EXISTS idx_traffic_signals_coords ON traffic_signals USING GIST(ST_Point(longitude, latitude));

CREATE INDEX IF NOT EXISTS idx_prediction_logs_timestamp ON prediction_logs(timestamp);
CREATE INDEX IF NOT EXISTS idx_prediction_logs_location ON prediction_logs(location);
CREATE INDEX IF NOT EXISTS idx_prediction_logs_type ON prediction_logs(prediction_type);

-- Create spatial index for road network
CREATE INDEX IF NOT EXISTS idx_road_network_geometry ON road_network USING GIST(geometry);

-- Create sample data for testing
INSERT INTO traffic_signals (intersection_id, location, latitude, longitude, current_phase, phase_duration, is_active, control_mode) VALUES
('INT_001', 'Times Square', 40.7589, -73.9851, 'green', 60, true, 'auto'),
('INT_002', 'Grand Central', 40.7614, -73.9776, 'red', 60, true, 'auto'),
('INT_003', 'Empire State Building', 40.7505, -73.9934, 'yellow', 60, true, 'auto'),
('INT_004', 'Central Park South', 40.7831, -73.9712, 'green', 60, true, 'auto');

-- Create sample road segments
INSERT INTO road_network (road_id, road_name, road_type, speed_limit, lanes, geometry, traffic_capacity) VALUES
('ROAD_001', 'Broadway', 'arterial', 50, 3, ST_GeomFromText('LINESTRING(-73.9851 40.7589, -73.9776 40.7614)', 4326), 150),
('ROAD_002', '5th Avenue', 'arterial', 40, 2, ST_GeomFromText('LINESTRING(-73.9776 40.7614, -73.9934 40.7505)', 4326), 100),
('ROAD_003', 'Park Avenue', 'arterial', 45, 3, ST_GeomFromText('LINESTRING(-73.9934 40.7505, -73.9712 40.7831)', 4326), 120);
