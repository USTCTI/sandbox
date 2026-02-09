import matplotlib.pyplot as plt
from fpdf import FPDF
import pandas as pd
import os
from datetime import datetime
from sandbox_sys.config import REPORT_FILENAME, REPORT_DIR

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Sandbox Security Test Report', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def generate_report(event_manager, system_monitor):
    stats = event_manager.get_stats()
    df_events = event_manager.get_dataframe()
    resource_log = system_monitor.resource_log
    
    # 1. Generate Charts
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Attack vs Defense Chart
    plt.figure(figsize=(10, 6))
    categories = ['Simulated Attacks', 'Detected', 'Blocked']
    values = [stats['attacks_simulated'], stats['attacks_detected'], stats['attacks_blocked']]
    plt.bar(categories, values, color=['red', 'orange', 'green'])
    plt.title('Attack Simulation Summary')
    chart1_path = os.path.join(REPORT_DIR, f'chart_summary_{timestamp_str}.png')
    plt.savefig(chart1_path)
    plt.close()

    # Resource Usage Chart
    if resource_log:
        df_res = pd.DataFrame(resource_log)
        plt.figure(figsize=(10, 6))
        # Convert absolute timestamp to relative seconds
        start_time = resource_log[0]['timestamp']
        df_res['seconds'] = df_res['timestamp'] - start_time
        
        plt.plot(df_res['seconds'], df_res['cpu'], label='CPU %')
        plt.plot(df_res['seconds'], df_res['memory'], label='Memory %')
        plt.title('System Resource Usage Over Time')
        plt.xlabel('Time (seconds)')
        plt.ylabel('Percentage')
        plt.legend()
        chart2_path = os.path.join(REPORT_DIR, f'chart_resources_{timestamp_str}.png')
        plt.savefig(chart2_path)
        plt.close()
    else:
        chart2_path = None

    # 2. Generate PDF
    pdf = PDFReport()
    pdf.add_page()
    
    # Executive Summary
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Executive Summary', 0, 1)
    pdf.set_font('Arial', '', 10)
    
    duration_mins = stats.get('duration', 0) / 60
    
    summary_text = (
        f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"Test Duration: {duration_mins:.2f} minutes\n"
        f"Total Attacks Simulated: {stats['attacks_simulated']}\n"
        f"Total Attacks Detected: {stats['attacks_detected']}\n"
        f"Attacks Successfully Blocked: {stats['attacks_blocked']}\n"
    )
    if stats['attacks_simulated'] > 0:
        detection_rate = (stats['attacks_detected'] / stats['attacks_simulated']) * 100
        summary_text += f"Detection Rate: {detection_rate:.2f}%\n"
    
    pdf.multi_cell(0, 10, summary_text)
    pdf.ln(5)
    
    # Charts
    pdf.image(chart1_path, x=10, w=180)
    pdf.ln(5)
    if chart2_path:
        pdf.image(chart2_path, x=10, w=180)
    
    # Event Log Table (Last 20 events)
    pdf.add_page()
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Recent Security Events (Log)', 0, 1)
    
    pdf.set_font('Arial', 'B', 9)
    # Header
    pdf.cell(40, 10, 'Time', 1)
    pdf.cell(25, 10, 'Type', 1)
    pdf.cell(30, 10, 'Source', 1)
    pdf.cell(95, 10, 'Description', 1)
    pdf.ln()
    
    pdf.set_font('Arial', '', 8)
    if not df_events.empty:
        # Sort by time desc and take last 20
        recent_events = df_events.tail(30).to_dict('records')
        for event in recent_events:
            time_str = event['timestamp'].strftime('%H:%M:%S')
            pdf.cell(40, 10, time_str, 1)
            pdf.cell(25, 10, str(event['type']), 1)
            pdf.cell(30, 10, str(event['source']), 1)
            pdf.cell(95, 10, str(event['description'])[:60], 1) # Truncate desc
            pdf.ln()
    
    pdf.output(REPORT_FILENAME, 'F')
    return REPORT_FILENAME
