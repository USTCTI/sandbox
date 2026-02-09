import time
import psutil
import threading
from sandbox_sys.config import CPU_THRESHOLD, MEMORY_THRESHOLD

class SystemMonitor:
    def __init__(self, event_manager):
        self.event_manager = event_manager
        self.running = False
        self.resource_log = []

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop)
        self.thread.daemon = True
        self.thread.start()

    def stop(self):
        self.running = False
        if hasattr(self, 'thread'):
            self.thread.join()

    def _monitor_loop(self):
        self.event_manager.log_event("SYSTEM", "Monitor", "System monitoring started")
        
        while self.running:
            cpu_percent = psutil.cpu_percent(interval=1)
            mem = psutil.virtual_memory()
            mem_percent = mem.percent

            # Log data for charts
            self.resource_log.append({
                'timestamp': time.time(),
                'cpu': cpu_percent,
                'memory': mem_percent
            })

            # Check thresholds
            if cpu_percent > CPU_THRESHOLD:
                self.event_manager.log_event(
                    "DEFENSE", "Monitor", 
                    f"High CPU usage detected: {cpu_percent}%", 
                    severity="WARNING"
                )
            
            if mem_percent > MEMORY_THRESHOLD:
                self.event_manager.log_event(
                    "DEFENSE", "Monitor", 
                    f"High Memory usage detected: {mem_percent}%", 
                    severity="WARNING"
                )

            # Keep log size manageable (optional, but good practice)
            if len(self.resource_log) > 10000:
                self.resource_log = self.resource_log[-10000:]
