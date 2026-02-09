import socket
import threading
import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from sandbox_sys.config import LOCALHOST, TARGET_SERVICE_PORT, DUMMY_FILE_DIR

class FileIntegrityHandler(FileSystemEventHandler):
    def __init__(self, event_manager):
        self.event_manager = event_manager

    def on_modified(self, event):
        if not event.is_directory:
            self.event_manager.log_event(
                "DEFENSE", "FileWatcher", 
                f"File modification detected: {event.src_path}", 
                severity="WARNING"
            )
            self.event_manager.record_stat('attacks_detected')

    def on_created(self, event):
        if not event.is_directory:
            self.event_manager.log_event(
                "DEFENSE", "FileWatcher", 
                f"Suspicious file created: {event.src_path}", 
                severity="WARNING"
            )
            self.event_manager.record_stat('attacks_detected')

    def on_deleted(self, event):
        if not event.is_directory:
            self.event_manager.log_event(
                "DEFENSE", "FileWatcher", 
                f"File deletion detected: {event.src_path}", 
                severity="WARNING"
            )
            self.event_manager.record_stat('attacks_detected')

class Defender:
    def __init__(self, event_manager):
        self.event_manager = event_manager
        self.running = False
        self.observer = Observer()
        self.blocked_ips = set()
        
    def start(self):
        self.running = True
        
        # Start File Watcher
        event_handler = FileIntegrityHandler(self.event_manager)
        self.observer.schedule(event_handler, DUMMY_FILE_DIR, recursive=False)
        self.observer.start()
        self.event_manager.log_event("SYSTEM", "Defender", "File Integrity Monitor started")

        # Start Network Listener (Honey Pot / Detection)
        self.net_thread = threading.Thread(target=self._network_monitor)
        self.net_thread.daemon = True
        self.net_thread.start()
        self.event_manager.log_event("SYSTEM", "Defender", "Network Intrusion Detection started")

    def stop(self):
        self.running = False
        self.observer.stop()
        self.observer.join()

    def _network_monitor(self):
        """
        Simulates a vulnerable service that logs connection attempts.
        """
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            server_socket.bind((LOCALHOST, TARGET_SERVICE_PORT))
            server_socket.listen(5)
            server_socket.settimeout(1.0) # Non-blocking accept loop
            
            while self.running:
                try:
                    client, addr = server_socket.accept()
                    ip = addr[0]
                    
                    if ip in self.blocked_ips:
                        client.close()
                        continue

                    # Simulate inspection
                    data = client.recv(1024)
                    
                    # Detection Logic
                    if b"ATTACK" in data or b"SCAN" in data:
                        self.event_manager.log_event(
                            "DEFENSE", "NetGuard", 
                            f"Malicious payload detected from {ip}", 
                            severity="ERROR"
                        )
                        self.event_manager.record_stat('attacks_detected')
                        self.event_manager.record_stat('attacks_blocked')
                        self.blocked_ips.add(ip) # Simple blocking simulation
                        client.send(b"BLOCKED")
                    elif b"LOGIN" in data:
                        self.event_manager.log_event(
                            "DEFENSE", "NetGuard", 
                            f"Brute force attempt detected from {ip}", 
                            severity="WARNING"
                        )
                        self.event_manager.record_stat('attacks_detected')
                        client.send(b"AUTH_FAILED")
                    else:
                        client.send(b"OK")
                        
                    client.close()
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        self.event_manager.log_event("DEFENSE", "NetGuard", f"Error: {str(e)}", severity="ERROR")
        
        except Exception as e:
             self.event_manager.log_event("DEFENSE", "NetGuard", f"Bind failed: {str(e)}", severity="ERROR")
        finally:
            server_socket.close()
