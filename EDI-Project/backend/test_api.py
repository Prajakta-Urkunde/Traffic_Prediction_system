"""
Test script for FastAPI Traffic Prediction System API

This script tests all major endpoints to ensure they work correctly.
"""

import asyncio
import aiohttp
import json
from datetime import datetime, timedelta
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class APITester:
    """Test class for API endpoints"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = None
        self.test_results = []
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def test_endpoint(self, method: str, endpoint: str, 
                          data: dict = None, params: dict = None,
                          expected_status: int = 200):
        """Test a single endpoint"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method.upper() == "GET":
                async with self.session.get(url, params=params) as response:
                    status = response.status
                    content = await response.json() if response.content_type == "application/json" else await response.text()
            
            elif method.upper() == "POST":
                async with self.session.post(url, json=data) as response:
                    status = response.status
                    content = await response.json() if response.content_type == "application/json" else await response.text()
            
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            success = status == expected_status
            result = {
                "method": method,
                "endpoint": endpoint,
                "status": status,
                "expected_status": expected_status,
                "success": success,
                "content": content if success else None,
                "error": content if not success else None
            }
            
            self.test_results.append(result)
            
            if success:
                logger.info(f"✅ {method} {endpoint} - Status: {status}")
            else:
                logger.error(f"❌ {method} {endpoint} - Status: {status}, Error: {content}")
            
            return result
            
        except Exception as e:
            error_result = {
                "method": method,
                "endpoint": endpoint,
                "status": "ERROR",
                "expected_status": expected_status,
                "success": False,
                "content": None,
                "error": str(e)
            }
            
            self.test_results.append(error_result)
            logger.error(f"❌ {method} {endpoint} - Exception: {e}")
            
            return error_result
    
    async def test_health_endpoint(self):
        """Test health check endpoint"""
        await self.test_endpoint("GET", "/health")
    
    async def test_traffic_data_endpoint(self):
        """Test traffic data endpoint"""
        # Test basic request
        await self.test_endpoint("GET", "/traffic-data")
        
        # Test with parameters
        await self.test_endpoint("GET", "/traffic-data", 
                               params={"limit": 10, "intersection_id": "INT_001"})
        
        # Test with time filters
        start_time = (datetime.now() - timedelta(hours=1)).isoformat()
        end_time = datetime.now().isoformat()
        await self.test_endpoint("GET", "/traffic-data",
                               params={"start_time": start_time, "end_time": end_time})
    
    async def test_violation_risk_endpoint(self):
        """Test violation risk endpoint"""
        # Test basic request
        await self.test_endpoint("GET", "/violation-risk")
        
        # Test with parameters
        await self.test_endpoint("GET", "/violation-risk",
                               params={"intersection_id": "INT_001", "risk_threshold": 0.5})
    
    async def test_heatmap_endpoint(self):
        """Test heatmap endpoint"""
        # Test basic request
        await self.test_endpoint("GET", "/heatmap")
        
        # Test with parameters
        await self.test_endpoint("GET", "/heatmap",
                               params={"grid_size": 30, "color_scheme": "plasma"})
    
    async def test_optimize_signal_endpoint(self):
        """Test signal optimization endpoints"""
        # Test optimization request
        optimization_request = {
            "intersection_id": "INT_001",
            "optimization_episodes": 10,  # Small number for testing
            "traffic_scenario": "normal",
            "optimization_target": "balanced"
        }
        
        result = await self.test_endpoint("POST", "/optimize-signal", 
                                       data=optimization_request, 
                                       expected_status=200)
        
        # If optimization started, test status endpoint
        if result and result.get("success") and result.get("content"):
            optimization_id = result["content"].get("optimization_id")
            if optimization_id:
                await self.test_endpoint("GET", f"/optimize-signal/{optimization_id}")
    
    async def test_intersections_endpoint(self):
        """Test intersections endpoint"""
        await self.test_endpoint("GET", "/intersections")
    
    async def test_system_stats_endpoint(self):
        """Test system statistics endpoint"""
        await self.test_endpoint("GET", "/system/stats")
    
    async def test_error_handling(self):
        """Test error handling"""
        # Test 404 error
        await self.test_endpoint("GET", "/nonexistent-endpoint", expected_status=404)
        
        # Test invalid parameters
        await self.test_endpoint("GET", "/traffic-data", 
                               params={"limit": -1}, expected_status=422)
        
        # Test invalid optimization request
        invalid_request = {
            "intersection_id": "INVALID_ID",
            "optimization_episodes": -1
        }
        await self.test_endpoint("POST", "/optimize-signal", 
                               data=invalid_request, expected_status=422)
    
    async def run_all_tests(self):
        """Run all API tests"""
        logger.info("🚀 Starting API Tests")
        logger.info("=" * 50)
        
        # Test all endpoints
        await self.test_health_endpoint()
        await self.test_traffic_data_endpoint()
        await self.test_violation_risk_endpoint()
        await self.test_heatmap_endpoint()
        await self.test_optimize_signal_endpoint()
        await self.test_intersections_endpoint()
        await self.test_system_stats_endpoint()
        await self.test_error_handling()
        
        # Print summary
        self.print_test_summary()
    
    def print_test_summary(self):
        """Print test summary"""
        total_tests = len(self.test_results)
        successful_tests = len([r for r in self.test_results if r["success"]])
        failed_tests = total_tests - successful_tests
        
        logger.info("=" * 50)
        logger.info("📊 TEST SUMMARY")
        logger.info("=" * 50)
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Successful: {successful_tests} ✅")
        logger.info(f"Failed: {failed_tests} ❌")
        logger.info(f"Success Rate: {(successful_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            logger.info("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    logger.info(f"  {result['method']} {result['endpoint']}: {result.get('error', 'Unknown error')}")
        
        logger.info("\n✅ SUCCESSFUL TESTS:")
        for result in self.test_results:
            if result["success"]:
                logger.info(f"  {result['method']} {result['endpoint']}: Status {result['status']}")


async def main():
    """Main test function"""
    async with APITester() as tester:
        await tester.run_all_tests()


if __name__ == "__main__":
    # Run tests
    asyncio.run(main())
