import time
import sys
import signal
from sandbox_sys.core.event_manager import EventManager
from sandbox_sys.core.monitor import SystemMonitor
from sandbox_sys.core.defender import Defender
from sandbox_sys.core.attacker import Attacker
from sandbox_sys.core.reporter import generate_report
from sandbox_sys.config import TEST_DURATION

def signal_handler(sig, frame):
    print("\n[!] Force stopping...")
    sys.exit(0)

def main():
    print("=== Python Local Sandbox Security Test System ===")
    print(f"Target Duration: {TEST_DURATION} seconds")
    print("Initializing modules...")

    # 1. Init Core
    event_manager = EventManager()
    
    # 2. Init Modules
    monitor = SystemMonitor(event_manager)
    defender = Defender(event_manager)
    attacker = Attacker(event_manager)

    # 3. Start Systems
    print("[+] Starting System Monitor...")
    monitor.start()
    
    print("[+] Starting Defender (File Watcher & Honey Pot)...")
    defender.start()
    
    # Allow defense to spin up
    time.sleep(2)
    
    print("[+] Starting Attacker (Simulation)...")
    attacker.start()

    # 4. Main Loop
    start_time = time.time()
    try:
        while True:
            elapsed = time.time() - start_time
            remaining = TEST_DURATION - elapsed
            
            if remaining <= 0:
                print("\n[!] Test duration completed.")
                break
                
            # Print status every 10 seconds
            if int(elapsed) % 10 == 0:
                stats = event_manager.stats
                print(f"Status: {int(elapsed)}s elapsed. "
                      f"Attacks: {stats['attacks_simulated']} | "
                      f"Detected: {stats['attacks_detected']} | "
                      f"Blocked: {stats['attacks_blocked']}")
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n[!] User interrupted test.")
    finally:
        print("\n[!] Stopping all modules...")
        attacker.stop()
        defender.stop()
        monitor.stop()
        
        print("[+] Generating Report...")
        try:
            report_path = generate_report(event_manager, monitor)
            print(f"[SUCCESS] Report generated at: {report_path}")
            
            # Print Final Stats
            stats = event_manager.get_stats()
            print("\n=== Final Statistics ===")
            print(f"Total Attacks: {stats['attacks_simulated']}")
            print(f"Detected: {stats['attacks_detected']}")
            print(f"Blocked: {stats['attacks_blocked']}")
            
        except Exception as e:
            print(f"[ERROR] Failed to generate report: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    main()
