"""
API Client for Traffic Prediction System

This module demonstrates how different components communicate through APIs
and provides a unified interface for interacting with the system.
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TrafficAPIClient:
    """
    Unified API client for the traffic prediction system
    """
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize API client
        
        Args:
            base_url: Base URL for the API
        """
        self.base_url = base_url
        self.session = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def _request(self, method: str, endpoint: str, 
                      data: Optional[Dict] = None, 
                      params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Make HTTP request to API
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            data: Request data
            params: Query parameters
            
        Returns:
            Response data
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            async with self.session.request(
                method=method,
                url=url,
                json=data,
                params=params
            ) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_data = await response.json().catch(lambda: {})
                    raise Exception(f"API Error {response.status}: {error_data}")
                    
        except Exception as e:
            logger.error(f"Request failed: {method} {url} - {e}")
            raise
    
    # Health and System Status
    async def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        return await self._request("GET", "/health")
    
    async def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        return await self._request("GET", "/system/stats")
    
    # Traffic Data Endpoints
    async def get_traffic_data(self, limit: int = 100, 
                            intersection_id: Optional[str] = None,
                            start_time: Optional[str] = None,
                            end_time: Optional[str] = None) -> Dict[str, Any]:
        """
        Get traffic data
        
        Args:
            limit: Maximum number of records
            intersection_id: Filter by intersection
            start_time: Start time filter
            end_time: End time filter
        """
        params = {"limit": limit}
        if intersection_id:
            params["intersection_id"] = intersection_id
        if start_time:
            params["start_time"] = start_time
        if end_time:
            params["end_time"] = end_time
            
        return await self._request("GET", "/traffic-data", params=params)
    
    async def report_traffic_data(self, traffic_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Report traffic data
        
        Args:
            traffic_data: Traffic data to report
        """
        return await self._request("POST", "/traffic-data", data=traffic_data)
    
    # Violation Risk Endpoints
    async def get_violation_risk(self, intersection_id: Optional[str] = None,
                               risk_threshold: float = 0.5) -> Dict[str, Any]:
        """
        Get violation risk data
        
        Args:
            intersection_id: Filter by intersection
            risk_threshold: Minimum risk threshold
        """
        params = {"risk_threshold": risk_threshold}
        if intersection_id:
            params["intersection_id"] = intersection_id
            
        return await self._request("GET", "/violation-risk", params=params)
    
    async def predict_violation(self, intersection_id: str, 
                              features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict violation probability
        
        Args:
            intersection_id: Intersection ID
            features: Feature data for prediction
        """
        return await self._request("POST", f"/predict/{intersection_id}", data=features)
    
    # Heatmap Endpoints
    async def get_heatmap_data(self, grid_size: int = 50,
                             color_scheme: str = "viridis",
                             include_intersections: bool = True) -> Dict[str, Any]:
        """
        Get heatmap data
        
        Args:
            grid_size: Heatmap grid size
            color_scheme: Color scheme for heatmap
            include_intersections: Include intersection data
        """
        params = {
            "grid_size": grid_size,
            "color_scheme": color_scheme,
            "include_intersections": include_intersections
        }
        return await self._request("GET", "/heatmap", params=params)
    
    # Signal Optimization Endpoints
    async def optimize_signal(self, intersection_id: str,
                           optimization_episodes: int = 100,
                           traffic_scenario: str = "normal",
                           optimization_target: str = "balanced") -> Dict[str, Any]:
        """
        Start signal optimization
        
        Args:
            intersection_id: Intersection ID
            optimization_episodes: Number of optimization episodes
            traffic_scenario: Traffic scenario
            optimization_target: Optimization target
        """
        data = {
            "intersection_id": intersection_id,
            "optimization_episodes": optimization_episodes,
            "traffic_scenario": traffic_scenario,
            "optimization_target": optimization_target
        }
        return await self._request("POST", "/optimize-signal", data=data)
    
    async def get_optimization_status(self, optimization_id: str) -> Dict[str, Any]:
        """
        Get optimization status
        
        Args:
            optimization_id: Optimization ID
        """
        return await self._request("GET", f"/optimize-signal/{optimization_id}")
    
    async def get_optimization_results(self, optimization_id: str) -> Dict[str, Any]:
        """
        Get optimization results
        
        Args:
            optimization_id: Optimization ID
        """
        return await self._request("GET", f"/optimize-signal/{optimization_id}/results")
    
    # Intersection Management
    async def get_intersections(self) -> Dict[str, Any]:
        """Get all intersections"""
        return await self._request("GET", "/intersections")
    
    async def get_intersection_details(self, intersection_id: str) -> Dict[str, Any]:
        """
        Get intersection details
        
        Args:
            intersection_id: Intersection ID
        """
        return await self._request("GET", f"/intersections/{intersection_id}")
    
    # Alert Management
    async def get_alerts(self, status: Optional[str] = None,
                        severity: Optional[str] = None,
                        limit: int = 50) -> Dict[str, Any]:
        """
        Get alerts
        
        Args:
            status: Alert status filter
            severity: Alert severity filter
            limit: Maximum number of alerts
        """
        params = {"limit": limit}
        if status:
            params["status"] = status
        if severity:
            params["severity"] = severity
            
        return await self._request("GET", "/alerts", params=params)
    
    async def acknowledge_alert(self, alert_id: str, user_id: str = "system") -> Dict[str, Any]:
        """
        Acknowledge alert
        
        Args:
            alert_id: Alert ID
            user_id: User ID
        """
        data = {"alert_id": alert_id, "user_id": user_id}
        return await self._request("POST", "/alerts/acknowledge", data=data)
    
    async def resolve_alert(self, alert_id: str, user_id: str = "system",
                          resolution: str = "Issue resolved") -> Dict[str, Any]:
        """
        Resolve alert
        
        Args:
            alert_id: Alert ID
            user_id: User ID
            resolution: Resolution description
        """
        data = {
            "alert_id": alert_id,
            "user_id": user_id,
            "resolution": resolution
        }
        return await self._request("POST", "/alerts/resolve", data=data)


class WorkflowDemonstration:
    """
    Demonstrates the complete workflow using API calls
    """
    
    def __init__(self, api_client: TrafficAPIClient):
        """
        Initialize workflow demonstration
        
        Args:
            api_client: API client instance
        """
        self.api_client = api_client
        self.workflow_results = []
    
    async def run_complete_workflow(self) -> Dict[str, Any]:
        """
        Run the complete workflow demonstration
        
        Returns:
            Workflow results
        """
        workflow_start = datetime.now()
        results = {
            "workflow_id": f"demo_{workflow_start.strftime('%Y%m%d_%H%M%S')}",
            "start_time": workflow_start.isoformat(),
            "steps": {},
            "success": True,
            "errors": []
        }
        
        try:
            logger.info("🚀 Starting workflow demonstration...")
            
            # Step 1: Health Check
            results["steps"]["health_check"] = await self._step_health_check()
            
            # Step 2: Get Traffic Data
            results["steps"]["traffic_data"] = await self._step_get_traffic_data()
            
            # Step 3: Get Violation Risk
            results["steps"]["violation_risk"] = await self._step_get_violation_risk()
            
            # Step 4: Get Heatmap Data
            results["steps"]["heatmap_data"] = await self._step_get_heatmap_data()
            
            # Step 5: Signal Optimization
            results["steps"]["signal_optimization"] = await self._step_signal_optimization()
            
            # Step 6: Check Alerts
            results["steps"]["alerts_check"] = await self._step_check_alerts()
            
            # Step 7: Get System Stats
            results["steps"]["system_stats"] = await self._step_get_system_stats()
            
            results["end_time"] = datetime.now().isoformat()
            results["duration"] = (datetime.now() - workflow_start).total_seconds()
            
            logger.info(f"✅ Workflow completed in {results['duration']:.2f}s")
            
        except Exception as e:
            results["success"] = False
            results["errors"].append(str(e))
            logger.error(f"❌ Workflow failed: {e}")
        
        self.workflow_results.append(results)
        return results
    
    async def _step_health_check(self) -> Dict[str, Any]:
        """Step 1: Health Check"""
        try:
            logger.info("🏥 Step 1: Health Check")
            health = await self.api_client.health_check()
            
            result = {
                "status": "success",
                "message": "API is healthy",
                "health": health
            }
            
            logger.info(f"   ✅ {result['message']}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Health check failed: {e}")
            return {"status": "failed", "error": str(e)}
    
    async def _step_get_traffic_data(self) -> Dict[str, Any]:
        """Step 2: Get Traffic Data"""
        try:
            logger.info("📊 Step 2: Get Traffic Data")
            traffic_data = await self.api_client.get_traffic_data(limit=10)
            
            result = {
                "status": "success",
                "message": f"Retrieved {len(traffic_data.get('data', []))} traffic records",
                "data_count": len(traffic_data.get('data', [])),
                "traffic_data": traffic_data
            }
            
            logger.info(f"   ✅ {result['message']}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to get traffic data: {e}")
            return {"status": "failed", "error": str(e)}
    
    async def _step_get_violation_risk(self) -> Dict[str, Any]:
        """Step 3: Get Violation Risk"""
        try:
            logger.info("⚠️ Step 3: Get Violation Risk")
            violation_data = await self.api_client.get_violation_risk(risk_threshold=0.5)
            
            high_risk_count = len([i for i in violation_data.get('intersections', []) 
                                 if i.get('risk_score', 0) > 0.7])
            
            result = {
                "status": "success",
                "message": f"Retrieved violation risk for {len(violation_data.get('intersections', []))} intersections",
                "intersection_count": len(violation_data.get('intersections', [])),
                "high_risk_count": high_risk_count,
                "violation_data": violation_data
            }
            
            logger.info(f"   ✅ {result['message']}")
            logger.info(f"   🚨 High risk intersections: {high_risk_count}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to get violation risk: {e}")
            return {"status": "failed", "error": str(e)}
    
    async def _step_get_heatmap_data(self) -> Dict[str, Any]:
        """Step 4: Get Heatmap Data"""
        try:
            logger.info("🗺️ Step 4: Get Heatmap Data")
            heatmap_data = await self.api_client.get_heatmap_data(grid_size=30)
            
            result = {
                "status": "success",
                "message": "Retrieved heatmap data",
                "grid_size": heatmap_data.get('metadata', {}).get('grid_size'),
                "bounds": heatmap_data.get('metadata', {}).get('bounds'),
                "max_risk": heatmap_data.get('metadata', {}).get('risk_statistics', {}).get('max_risk'),
                "heatmap_data": heatmap_data
            }
            
            logger.info(f"   ✅ {result['message']}")
            logger.info(f"   📊 Grid size: {result['grid_size']}")
            logger.info(f"   📈 Max risk: {result['max_risk']:.3f}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to get heatmap data: {e}")
            return {"status": "failed", "error": str(e)}
    
    async def _step_signal_optimization(self) -> Dict[str, Any]:
        """Step 5: Signal Optimization"""
        try:
            logger.info("🚦 Step 5: Signal Optimization")
            
            # Start optimization
            optimization = await self.api_client.optimize_signal(
                intersection_id="INT_001",
                optimization_episodes=20,  # Reduced for demo
                traffic_scenario="normal"
            )
            
            optimization_id = optimization.get('optimization_id')
            
            # Wait for completion (simplified)
            await asyncio.sleep(2)
            
            # Get status
            status = await self.api_client.get_optimization_status(optimization_id)
            
            result = {
                "status": "success",
                "message": f"Started optimization for INT_001",
                "optimization_id": optimization_id,
                "status": status.get('status'),
                "progress": status.get('progress', 0)
            }
            
            logger.info(f"   ✅ {result['message']}")
            logger.info(f"   🔄 Status: {result['status']}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Signal optimization failed: {e}")
            return {"status": "failed", "error": str(e)}
    
    async def _step_check_alerts(self) -> Dict[str, Any]:
        """Step 6: Check Alerts"""
        try:
            logger.info("🚨 Step 6: Check Alerts")
            alerts = await self.api_client.get_alerts(limit=10)
            
            active_alerts = [a for a in alerts.get('alerts', []) if a.get('status') == 'active']
            
            result = {
                "status": "success",
                "message": f"Retrieved {len(alerts.get('alerts', []))} alerts",
                "total_alerts": len(alerts.get('alerts', [])),
                "active_alerts": len(active_alerts),
                "alerts": alerts
            }
            
            logger.info(f"   ✅ {result['message']}")
            logger.info(f"   🚨 Active alerts: {result['active_alerts']}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to check alerts: {e}")
            return {"status": "failed", "error": str(e)}
    
    async def _step_get_system_stats(self) -> Dict[str, Any]:
        """Step 7: Get System Stats"""
        try:
            logger.info("📊 Step 7: Get System Stats")
            stats = await self.api_client.get_system_stats()
            
            result = {
                "status": "success",
                "message": "Retrieved system statistics",
                "stats": stats
            }
            
            logger.info(f"   ✅ {result['message']}")
            return result
            
        except Exception as e:
            logger.error(f"   ❌ Failed to get system stats: {e}")
            return {"status": "failed", "error": str(e)}
    
    def print_workflow_summary(self, results: Dict[str, Any]) -> None:
        """Print workflow summary"""
        print("\n" + "="*60)
        print("🚦 WORKFLOW DEMONSTRATION SUMMARY")
        print("="*60)
        print(f"Workflow ID: {results['workflow_id']}")
        print(f"Start Time: {results['start_time']}")
        print(f"End Time: {results['end_time']}")
        print(f"Duration: {results['duration']:.2f}s")
        print(f"Success: {'✅' if results['success'] else '❌'}")
        
        print("\n📋 Step Results:")
        for step, result in results['steps'].items():
            status_icon = "✅" if result['status'] == 'success' else "❌"
            print(f"   {status_icon} {step}: {result.get('message', 'No message')}")
        
        if results['errors']:
            print(f"\n❌ Errors:")
            for error in results['errors']:
                print(f"   - {error}")
        
        print("="*60)


async def main():
    """Main demonstration function"""
    print("🚦 Traffic Prediction System API Demonstration")
    print("="*50)
    
    # Create API client
    async with TrafficAPIClient() as client:
        # Create workflow demonstration
        demo = WorkflowDemonstration(client)
        
        try:
            # Run complete workflow
            results = await demo.run_complete_workflow()
            
            # Print summary
            demo.print_workflow_summary(results)
            
            # Save results
            import os
            os.makedirs('integration/output', exist_ok=True)
            
            with open('integration/workflow_demo_results.json', 'w') as f:
                json.dump(results, f, indent=2, default=str)
            
            print(f"\n📁 Results saved to: integration/workflow_demo_results.json")
            
        except Exception as e:
            print(f"❌ Demonstration failed: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
