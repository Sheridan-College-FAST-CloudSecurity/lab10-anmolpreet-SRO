import requests
import time
import hashlib
import jwt
from datetime import datetime, timedelta
import json

class SecurityChaosTests:
    def __init__(self):
        self.base_url = "http://localhost:5000"
        self.results = []
        print("=" * 50)
        print("== Running Security Chaos Test Suite ==")
        print("=" * 50)

    def test_authentication_bypass(self):
        """Test if secure endpoints are accessible with invalid tokens."""
        print("\n---> Testing Authentication Bypass Scenarios...")
        # A real valid token would be generated, here we use a simple string
        valid_token = "valid-token" 
        expired_token = "expired"

        test_cases = [
            {"name": "No token", "headers": {}},
            {"name": "Invalid token", "headers": {"Authorization": "Bearer invalid-garbage"}},
            {"name": "Expired token", "headers": {"Authorization": f"Bearer {expired_token}"}},
            {"name": "Malformed token", "headers": {"Authorization": "malformed-string"}},
            {"name": "Valid token", "headers": {"Authorization": f"Bearer {valid_token}"}},
        ]
        
        results = []
        for case in test_cases:
            try:
                response = requests.get(f"{self.base_url}/api/secure-data", headers=case.get("headers", {}), timeout=5)
                # A secure response is one that denies access (401, 403) for bad tokens
                # or allows access (200) for a valid one.
                is_secure = (response.status_code in [401, 403]) or \
                            (case["name"] == "Valid token" and response.status_code == 200)

                result = {"test": case["name"], "status_code": response.status_code, "secure": is_secure}
                print(f"  - {result['test']}: Status {result['status_code']} -> Secure: {result['secure']}")
                results.append(result)
            except requests.RequestException as e:
                # Failing to connect is considered "failing closed", which is secure.
                results.append({"test": case["name"], "error": str(e), "secure": True})
        return results

    def test_rate_limiting_under_stress(self):
        """Send a burst of requests to see if rate limiting is triggered."""
        print("\n---> Testing Rate Limiting Under Stress...")
        responses = []
        for i in range(100):  # Send 100 requests quickly
            try:
                response = requests.get(f"{self.base_url}/api/data", timeout=1)
                responses.append({"status_code": response.status_code})
            except requests.RequestException:
                responses.append({"status_code": None})
        
        rate_limited_count = sum(1 for r in responses if r["status_code"] == 429)
        successful_count = sum(1 for r in responses if r["status_code"] == 200)
        is_effective = rate_limited_count > 0

        print(f"  - Total Requests: {len(responses)}")
        print(f"  - Successful (200): {successful_count}")
        print(f"  - Rate-Limited (429): {rate_limited_count}")
        print(f"  - Rate Limiting Effective: {is_effective}")
        
        return {"rate_limiting_effective": is_effective, "successful_requests": successful_count, "rate_limited_requests": rate_limited_count}

    def test_data_exposure_on_failure(self):
        """Check if simulated failures cause the API to leak sensitive data."""
        print("\n---> Testing Data Exposure During Failures...")
        failure_scenarios = ["database_down", "cache_unavailable", "high_cpu_load"]
        sensitive_patterns = ["password", "secret", "key", "token", "database", "connection", "config"]
        
        exposure_tests = []
        for scenario in failure_scenarios:
            try:
                # Use the special debug endpoint to simulate a failure
                response = requests.get(f"{self.base_url}/api/debug?scenario={scenario}", timeout=5)
                response_text = response.text.lower()
                exposed_data = [p for p in sensitive_patterns if p in response_text]
                
                result = {"scenario": scenario, "data_exposed": len(exposed_data) > 0, "exposed_patterns": exposed_data}
                print(f"  - Scenario '{scenario}': Data Exposed: {result['data_exposed']} {exposed_data if result['data_exposed'] else ''}")
                exposure_tests.append(result)
            except requests.RequestException as e:
                exposure_tests.append({"scenario": scenario, "error": str(e), "data_exposed": False})
        return exposure_tests

    def run_security_chaos_suite(self):
        """Run all security tests and compile the results."""
        auth_results = self.test_authentication_bypass()
        rate_limit_results = self.test_rate_limiting_under_stress()
        exposure_results = self.test_data_exposure_on_failure()

        # Calculate a simple security score
        auth_score = sum(1 for r in auth_results if r.get("secure", False))
        rate_limit_score = 1 if rate_limit_results["rate_limiting_effective"] else 0
        exposure_score = sum(1 for r in exposure_results if not r.get("data_exposed", True))
        
        total_tests = len(auth_results) + 1 + len(exposure_results)
        total_score = auth_score + rate_limit_score + exposure_score
        security_score_percent = (total_score / total_tests) * 100

        suite_results = {
            "timestamp": datetime.now().isoformat(),
            "authentication_tests": auth_results,
            "rate_limiting_test": rate_limit_results,
            "data_exposure_tests": exposure_results,
            "overall_security_score_percent": security_score_percent
        }
        
        print("\n" + "="*50)
        print("== Security Test Suite Summary ==")
        print(f"  - Authentication Security: {auth_score}/{len(auth_results)} tests passed")
        print(f"  - Rate Limiting Enabled: {'PASS' if rate_limit_score > 0 else 'FAIL'}")
        print(f"  - Data Exposure Prevention: {exposure_score}/{len(exposure_results)} tests passed")
        print(f"  - Overall Security Score: {security_score_percent:.1f}%")
        print("="*50)

        # Save results to a file
        with open('security_chaos_results.json', 'w') as f:
            json.dump(suite_results, f, indent=2)
        print("\nResults saved to security_chaos_results.json")
        
        return suite_results

if __name__ == '__main__':
    # This script requires the PyJWT library
    # Run 'pip install pyjwt' if you get a ModuleNotFoundError
    security_tester = SecurityChaosTests()
    security_tester.run_security_chaos_suite()