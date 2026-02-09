import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, 'logs')
REPORT_DIR = os.path.join(BASE_DIR, 'reports')
DUMMY_FILE_DIR = os.path.join(BASE_DIR, 'dummy_files')

# Ensure directories exist
for d in [LOG_DIR, REPORT_DIR, DUMMY_FILE_DIR]:
    os.makedirs(d, exist_ok=True)

# Test Configuration
TEST_DURATION = 120 * 60  # 2 hours in seconds
# TEST_DURATION = 30 # Short duration for verification

# Network Configuration
LOCALHOST = "127.0.0.1"
SAFE_PORT_RANGE_START = 50000
SAFE_PORT_RANGE_END = 50100
TARGET_SERVICE_PORT = 50005 # A dummy service to attack

# Attack Configuration
ATTACK_INTERVAL = 5  # Seconds between attacks
BRUTE_FORCE_ATTEMPTS = 20

# Defense Configuration
CPU_THRESHOLD = 80.0  # Percent
MEMORY_THRESHOLD = 80.0 # Percent
CONNECTION_THRESHOLD = 10 # Connections per second to trigger alert

# Reporting
REPORT_FILENAME = os.path.join(REPORT_DIR, 'sandbox_report.pdf')
