import time
import requests
import statistics
from dataclasses import dataclass
from typing import List, Callable
import logging

# Set up basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

@dataclass
class Hypothesis:
    name: str
    description: str
    steady_state_condition: Callable[[], float]
    chaos_action: Callable[[], None]
    expected_outcome: str
    tolerance_threshold: float

class HypothesisTest:
    def __init__(self):
        self.results = []

    def measure_steady_state(self, condition_func: Callable, duration: int = 30, interval: int = 1) -> List[float]:
        """Measure system metric over a duration to establish a baseline."""
        measurements = []
        start_time = time.time()
        logging.info(f"Measuring metric for {duration} seconds...")
        while time.time() - start_time < duration:
            try:
                measurement = condition_func()
                if measurement is not None:
                    measurements.append(measurement)
                    logging.info(f"  -> Measurement: {measurement:.2f} ms")
            except Exception as e:
                logging.warning(f"  -> Failed to get measurement: {e}")
                measurements.append(None)
            time.sleep(interval)
        return [m for m in measurements if m is not None]

    def run_hypothesis_test(self, hypothesis: Hypothesis):
        """Run a complete hypothesis-driven chaos experiment."""
        print("\n" + "="*60)
        print(f"HYPOTHESIS: {hypothesis.name}")
        print(f"DESCRIPTION: {hypothesis.description}")
        print(f"EXPECTED: {hypothesis.expected_outcome}")
        print("="*60)

        # 1. Measure steady state before introducing chaos
        steady_state_measurements = self.measure_steady_state(hypothesis.steady_state_condition)
        if not steady_state_measurements:
            logging.error("Could not establish a steady state. Aborting test.")
            return

        steady_state_avg = statistics.mean(steady_state_measurements)
        print(f"\n[PHASE 1] Steady State Average Response Time: {steady_state_avg:.2f} ms")
        
        # 2. Introduce chaos
        print("\n[PHASE 2] Introducing chaos...")
        hypothesis.chaos_action()
        time.sleep(2) # Give a moment for chaos to settle

        # 3. Measure during the chaos experiment
        print("\n[PHASE 3] Measuring system state during chaos...")
        chaos_state_measurements = self.measure_steady_state(hypothesis.steady_state_condition, duration=60)
        if not chaos_state_measurements:
            logging.error("Could not measure system during chaos. Analysis may be inaccurate.")
            chaos_state_avg = float('inf')
        else:
            chaos_state_avg = statistics.mean(chaos_state_measurements)

        print(f"\n[PHASE 4] Chaos State Average Response Time: {chaos_state_avg:.2f} ms")
        
        # 4. Analyze results and verify hypothesis
        degradation = ((chaos_state_avg - steady_state_avg) / steady_state_avg) * 100
        within_tolerance = abs(degradation) < hypothesis.tolerance_threshold

        result = {
            'hypothesis': hypothesis.name,
            'steady_state_avg': steady_state_avg,
            'chaos_state_avg': chaos_state_avg,
            'degradation_percent': degradation,
            'within_tolerance': within_tolerance,
            'timestamp': time.time()
        }
        self.results.append(result)

        print("\n" + "-"*60)
        print("ANALYSIS & RESULTS:")
        print(f"  -> Performance Degradation: {degradation:.1f}%")
        print(f"  -> Is within tolerance ({hypothesis.tolerance_threshold}%): {within_tolerance}")
        print(f"  -> TEST STATUS: {'PASS' if within_tolerance else 'FAIL'}")
        print("-"*60 + "\n")
        return result

def api_response_time() -> float:
    """Measure the response time of the /api/data endpoint in milliseconds."""
    try:
        start_time = time.time()
        response = requests.get('http://localhost:5000/api/data', timeout=5)
        end_time = time.time()
        if response.status_code == 200:
            return (end_time - start_time) * 1000  # Convert to ms
        return None
    except requests.RequestException:
        return None

def run_hypothesis_tests():
    tester = HypothesisTest()
    
    # In a real scenario, this lambda would trigger a real fault,
    # e.g., using docker to pause the database container.
    # For this lab, it just prints a message.
    simulated_db_slowdown_action = lambda: logging.info("--> CHAOS ACTION: Simulating database slowdown...")

    hypotheses = [
        Hypothesis(
            name="API Resilience to Database Failure",
            description="The API should maintain acceptable response times even when the database is slow or unavailable.",
            steady_state_condition=api_response_time,
            chaos_action=simulated_db_slowdown_action,
            expected_outcome="Response time increases but degradation is less than 50%.",
            tolerance_threshold=50.0
        )
    ]
    
    for hypothesis in hypotheses:
        tester.run_hypothesis_test(hypothesis)
    
    return tester.results

if __name__ == '__main__':
    results = run_hypothesis_tests()
    print("\nSUMMARY OF ALL TESTS:")
    for result in results:
        status = "PASS" if result['within_tolerance'] else "FAIL"
        print(f"  - [{status}] {result['hypothesis']}: Degradation {result['degradation_percent']:.1f}%")