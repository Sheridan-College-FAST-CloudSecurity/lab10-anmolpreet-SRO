import docker
import time
import requests
import random
import logging
from datetime import datetime

class ChaosEngineer:
    def __init__(self):
        self.client = docker.from_env()
        self.setup_logging()

    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)

    def kill_random_container(self, service_pattern="lab10-anmol"):
        """Kill a random container matching the pattern"""
        containers = self.client.containers.list(
            filters={"name": service_pattern}
        )
        if not containers:
            self.logger.warning("No containers found matching pattern")
            return False
        
        target = random.choice(containers)
        self.logger.info(f"Killing container: {target.name}")
        try:
            target.kill()
            return True
        except Exception as e:
            self.logger.error(f"Failed to kill container: {e}")
            return False

    def network_partition(self, container_name, duration=30):
        """Simulate network partition by stopping/starting container"""
        try:
            container = self.client.containers.get(container_name)
            self.logger.info(f"Stopping {container_name} for {duration}s")
            container.stop()
            time.sleep(duration)
            container.start()
            self.logger.info(f"Restarted {container_name}")
            return True
        except Exception as e:
            self.logger.error(f"Network partition failed: {e}")
            return False

    def cpu_stress(self, container_name, duration=60):
        """Apply CPU stress to container"""
        try:
            container = self.client.containers.get(container_name)
            self.logger.info(f"Applying CPU stress to {container_name} for {duration}s")
            stress_cmd = f"sh -c 'timeout {duration} yes > /dev/null &'"
            container.exec_run(stress_cmd, detach=True)
            return True
        except Exception as e:
            self.logger.error(f"CPU stress failed: {e}")
            return False

    def monitor_system_health(self, duration=60, interval=5):
        """Monitor system health during chaos experiments"""
        start_time = time.time()
        health_data = []
        while time.time() - start_time < duration:
            try:
                response = requests.get('http://localhost:5000/health', timeout=2)
                api_healthy = response.status_code == 200
            except:
                api_healthy = False
            
            try:
                response = requests.get('http://localhost:8080', timeout=2)
                web_healthy = response.status_code == 200
            except:
                web_healthy = False
                
            health_record = {
                'timestamp': datetime.now().isoformat(),
                'api_healthy': api_healthy,
                'web_healthy': web_healthy
            }
            health_data.append(health_record)
            self.logger.info(f"Health check: API={'Healthy' if api_healthy else 'Down'}, Web={'Healthy' if web_healthy else 'Down'}")
            time.sleep(interval)
        return health_data

def run_chaos_experiment():
    chaos = ChaosEngineer()
    print("==================================================")
    print("==      Starting Chaos Engineering Experiment   ==")
    print("==================================================")
    
  
    api_container_name = "lab10-anmol-api-1"
    
    experiments = [
        ("Container Kill", lambda: chaos.kill_random_container("lab10-anmol")),
        ("Network Partition", lambda: chaos.network_partition(api_container_name, 30)),
        ("CPU Stress", lambda: chaos.cpu_stress(api_container_name, 60))
    ]
    
    for exp_name, exp_func in experiments:
        print(f"\n---> Running experiment: {exp_name}")
        success = exp_func()
        if success:
            print(f"'{exp_name}' executed. Monitoring system for 60 seconds...")
            health_data = chaos.monitor_system_health(60, 5)
            
            total_checks = len(health_data)
            api_healthy_checks = sum(1 for h in health_data if h['api_healthy'])
            web_healthy_checks = sum(1 for h in health_data if h['web_healthy'])
            
            api_availability = (api_healthy_checks / total_checks) * 100 if total_checks > 0 else 0
            web_availability = (web_healthy_checks / total_checks) * 100 if total_checks > 0 else 0
            
            print(f"API availability during experiment: {api_availability:.1f}%")
            print(f"Web availability during experiment: {web_availability:.1f}%")
        else:
            print(f"'{exp_name}' failed to execute.")
        
        print("Waiting 10 seconds before next experiment...")
        time.sleep(10)

if __name__ == '__main__':
    run_chaos_experiment()
