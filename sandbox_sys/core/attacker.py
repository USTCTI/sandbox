import socket
import time
import random
import os
import threading
from sandbox_sys.config import (
    LOCALHOST, SAFE_PORT_RANGE_START, SAFE_PORT_RANGE_END, 
    TARGET_SERVICE_PORT, DUMMY_FILE_DIR, BRUTE_FORCE_ATTEMPTS
)

class Attacker:
    def __init__(self, event_manager):
        self.event_manager = event_manager
        self.running = False
        self.threads = []

    def start(self):
        self.running = True
        
        # Launch attack threads
        t1 = threading.Thread(target=self._run_port_scan_simulation)
        t2 = threading.Thread(target=self._run_brute_force_simulation)
        t3 = threading.Thread(target=self._run_file_tamper_simulation)
        
        for t in [t1, t2, t3]:
            t.daemon = True
            t.start()
            self.threads.append(t)
            
        self.event_manager.log_event("SYSTEM", "Attacker", "Attack simulations started")

    def stop(self):
        self.running = False
        for t in self.threads:
            t.join()

    def _run_port_scan_simulation(self):
        """Randomly connects to ports in the safe range."""
        while self.running:
            time.sleep(random.randint(5, 15))
            target_port = random.randint(SAFE_PORT_RANGE_START, SAFE_PORT_RANGE_END)
            self.event_manager.log_event("ATTACK", "PortScanner", f"Scanning port {target_port}")
            self.event_manager.record_stat('attacks_simulated')
            
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(1)
                s.connect((LOCALHOST, target_port))
                s.send(b"SCAN_TEST")
                s.close()
            except:
                pass # Expected failure for closed ports

    def _run_brute_force_simulation(self):
        """Attempts to connect to the Defender's Honey Pot."""
        while self.running:
            time.sleep(random.randint(10, 20))
            self.event_manager.log_event("ATTACK", "BruteForce", "Starting dictionary attack simulation")
            
            for _ in range(5): # Burst of 5 attempts
                if not self.running: break
                self.event_manager.record_stat('attacks_simulated')
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    s.settimeout(1)
                    s.connect((LOCALHOST, TARGET_SERVICE_PORT))
                    s.send(b"LOGIN user:admin pass:1234")
                    response = s.recv(1024)
                    s.close()
                    
                    if b"BLOCKED" in response:
                        self.event_manager.log_event("ATTACK", "BruteForce", "IP Blocked by defender")
                        time.sleep(5) # Wait before trying again
                        break
                except:
                    pass
                time.sleep(0.5)

    def _run_file_tamper_simulation(self):
        """Creates/Modifies files to trigger the file watcher."""
        while self.running:
            time.sleep(random.randint(15, 30))
            action = random.choice(['create', 'modify', 'delete'])
            filename = f"malware_{random.randint(1000,9999)}.exe"
            filepath = os.path.join(DUMMY_FILE_DIR, filename)
            
            self.event_manager.record_stat('attacks_simulated')
            
            try:
                if action == 'create':
                    self.event_manager.log_event("ATTACK", "RansomwareSim", f"Dropping payload: {filename}")
                    with open(filepath, 'w') as f:
                        f.write("MALICIOUS CODE")
                
                elif action == 'modify':
                    # Find an existing file
                    files = os.listdir(DUMMY_FILE_DIR)
                    if files:
                        target = os.path.join(DUMMY_FILE_DIR, random.choice(files))
                        self.event_manager.log_event("ATTACK", "RansomwareSim", f"Encrypting file: {target}")
                        with open(target, 'a') as f:
                            f.write("ENCRYPTED")
                            
                elif action == 'delete':
                    files = os.listdir(DUMMY_FILE_DIR)
                    if files:
                        target = os.path.join(DUMMY_FILE_DIR, random.choice(files))
                        self.event_manager.log_event("ATTACK", "Wiper", f"Deleting evidence: {target}")
                        os.remove(target)
            except Exception as e:
                pass
