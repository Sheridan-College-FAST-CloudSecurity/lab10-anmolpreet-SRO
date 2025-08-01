import yaml
import time
import subprocess
import json

class LitmusSimulator:
    def __init__(self):
        self.experiments = []

    def create_pod_kill_experiment(self):
        """Creates a YAML-like dictionary for a pod-kill experiment."""
        experiment = {
            'apiVersion': 'litmuschaos.io/v1alpha1',
            'kind': 'ChaosExperiment',
            'metadata': {
                'name': 'pod-delete',
                'labels': {'name': 'pod-delete'}
            },
            'spec': {
                'definition': {
                    'scope': 'Namespaced',
                    'permissions': ['create', 'list', 'get', 'delete'],
                    'image': 'litmuschaos/go-runner:latest',
                    'command': ['/bin/bash'],
                    'args': ['-c', 'kubectl delete pod -l app=target --force --grace-period=0']
                }
            }
        }
        return experiment

    def create_network_chaos_experiment(self):
        """Creates a YAML-like dictionary for a network-latency experiment."""
        experiment = {
            'apiVersion': 'litmuschaos.io/v1alpha1',
            'kind': 'ChaosExperiment',
            'metadata': {'name': 'network-latency'},
            'spec': {
                'definition': {
                    'scope': 'Namespaced',
                    'image': 'litmuschaos/go-runner:latest',
                    'args': ['tc qdisc add dev eth0 root netem delay 100ms 10ms']
                }
            }
        }
        return experiment

    def simulate_experiment_execution(self, experiment_name):
        """Simulates running a chaos experiment by printing phases."""
        print(f"\n---> Executing '{experiment_name}' experiment...")
        phases = [
            "Phase 1: Pre-chaos check",
            "Phase 2: Chaos injection",
            "Phase 3: Post-chaos check",
            "Phase 4: Result analysis"
        ]
        for phase in phases:
            print(f"  - {phase}...")
            time.sleep(1)  # Simulate work being done
        
        success_rate = 85.5  # Simulated result
        print(f"  ==> Experiment completed. Success rate: {success_rate}%")
        return {
            'experiment': experiment_name,
            'success_rate': success_rate,
            'status': 'completed'
        }

def demonstrate_litmus_concepts():
    simulator = LitmusSimulator()
    print("="*50)
    print("Litmus Chaos Engineering Demonstration")
    print("="*50)

    # 1. Generate experiment definitions
    pod_kill = simulator.create_pod_kill_experiment()
    network_chaos = simulator.create_network_chaos_experiment()
    
    print("\nGenerated Chaos Experiment (YAML format):")
    print("-" * 40)
    print(yaml.dump(pod_kill, default_flow_style=False))
    print("-" * 40)

    # 2. Simulate running the experiments
    results = []
    experiments_to_run = ['pod-delete', 'network-latency', 'cpu-hog']
    for exp in experiments_to_run:
        result = simulator.simulate_experiment_execution(exp)
        results.append(result)
        time.sleep(2)

    print("\n\n--- Experiment Results Summary ---")
    for result in results:
        print(f"  - {result['experiment']}: {result['success_rate']}% success (simulated)")
    return results

if __name__ == '__main__':
    # The script uses the 'yaml' library, which may need to be installed.
    # Run 'pip install pyyaml' if you get a ModuleNotFoundError.
    demonstrate_litmus_concepts()