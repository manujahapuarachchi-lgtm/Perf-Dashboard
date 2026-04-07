import pandas as pd
from openpyxl import load_workbook
import datetime
import os

def save_metrics_append_with_title(raw_data, metrics, app_version="Unknown", app_version_code="Unknown", title="Script", filename="passenger_performance_automation_results.xlsx"):
    # -------------------- Timestamp --------------------
    now = datetime.datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    
    # -------------------- Prepare Summary Row --------------------
    summary_df = pd.DataFrame({
        "App Version": [app_version],
        "App Version Code": [app_version_code],
        "Title": [title],
        "Date": [date_str],
        "Time": [time_str],
        "CPU Avg (%)": [metrics['cpu_avg']],
        "CPU Max (%)": [metrics['cpu_max']],
        "Memory Avg (KB)": [metrics['mem_avg']],
        "Memory Max (KB)": [metrics['mem_max']],
        "UI Jank Avg (%)": [metrics['jank_avg']],
        "UI Jank Max (%)": [metrics['jank_max']],
        "Temp Avg (°C)": [metrics['temp_avg']],
        "Temp Max (°C)": [metrics['temp_max']],
        "Temp Min (°C)": [metrics['temp_min']],
        "Net RX Avg (KB/s)": [metrics['net_rx_avg_kb']],
        "Net RX Max (KB/s)": [metrics['net_rx_max_kb']],
        "Net RX Total (KB)": [metrics['net_rx_total_kb']],
        "Net TX Avg (KB/s)": [metrics['net_tx_avg_kb']],
        "Net TX Max (KB/s)": [metrics['net_tx_max_kb']],
        "Net TX Total (KB)": [metrics['net_tx_total_kb']]
    })

    # -------------------- Append to Excel --------------------
    if os.path.exists(filename):
        # 1. Open in append mode. Pandas automatically loads the 'book' for you.
        with pd.ExcelWriter(filename, engine="openpyxl", mode="a", if_sheet_exists="overlay") as writer:
            
            # 2. DELETE THE LINE: writer.book = load_workbook(filename)
            
            # 3. Access the automatically loaded book to find the last row
            if "Metrics" in writer.book.sheetnames:
                startrow = writer.book["Metrics"].max_row
            else:
                startrow = 0
                
            summary_df.to_excel(writer, sheet_name="Metrics", index=False, header=(startrow == 0), startrow=startrow)
    else:
        # File does not exist → create new (Using openpyxl for consistency)
        with pd.ExcelWriter(filename, engine="openpyxl") as writer:
            summary_df.to_excel(writer, sheet_name="Metrics", index=False)

    print(f"✅ Metrics appended to Excel: {filename}")