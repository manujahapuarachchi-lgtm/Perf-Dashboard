import threading
import time
import subprocess
import statistics
import re

class SamplerHelper:
    def __init__(self, package_name, interval=1):
        self.package_name = package_name
        self.interval = interval
        self._thread = None
        self._stop_event = threading.Event()
        self.cpu_samples = []
        self.mem_samples = []
        self.temp_samples = []
        self.net_rx_samples = []
        self.net_tx_samples = []
        self.jank_samples = []
        self._last_net_rx = 0
        self._last_net_tx = 0

        # Get UID of the app
        self._uid = self.get_app_uid()
        self.cpu_cores = self._get_cpu_core_count()
        
        print(f"⚙️  Detected {self.cpu_cores} physical CPU cores.")
        print(f"🆔 App UID: {self._uid}")
        

    def _get_cpu_core_count(self):
        try:
            output = subprocess.check_output("adb shell cat /sys/devices/system/cpu/present", shell=True).decode().strip()
            if '-' in output:
                low, high = output.split('-')
                return int(high) - int(low) + 1
            return 1 
        except:
            return 6

    def get_app_uid(self):
        try:
            output = subprocess.check_output(
                f"adb shell dumpsys package {self.package_name}",
                shell=True
            ).decode("utf-8", errors="ignore").strip()

            for line in output.splitlines():
                line = line.strip()
                if line.startswith("appId="):
                    uid_str = line.split("appId=")[1].split()[0]  # get only the number
                    return int(uid_str)

            print("UID not found in dumpsys output")
            return None

        except Exception as e:
            print("Failed to get UID:", e)
            return None

    def reset(self):
        self.cpu_samples = []
        self.mem_samples = []
        self.temp_samples = []
        self.net_rx_samples = []
        self.net_tx_samples = []
        self.jank_samples = []
        self._last_net_rx = 0
        self._last_net_tx = 0


    def _parse_memory(self, mem_str):
        """Convert memory string with units (G, M, K) to KB float."""
        mem_str = mem_str.strip().upper()
        try:
            if mem_str.endswith('G'):
                return float(mem_str[:-1]) * 1024 * 1024  # GB to KB
            elif mem_str.endswith('M'):
                return float(mem_str[:-1]) * 1024         # MB to KB
            elif mem_str.endswith('K'):
                return float(mem_str[:-1])                # KB
            else:
                return float(mem_str)                     # Already numeric KB
        except:
            return 0.0    

    def _get_network_usage(self):
        try:
            output = subprocess.check_output(
                "adb shell cat /proc/net/dev",
                shell=True
            ).decode()

            rx = tx = 0
            for line in output.splitlines():
                if "wlan0" in line or "rmnet" in line:
                    parts = line.split()
                    rx += int(parts[1])
                    tx += int(parts[9])

            if self._last_net_rx == 0:
                self._last_net_rx = rx
                self._last_net_tx = tx
                return 0.0, 0.0

            delta_rx = (rx - self._last_net_rx) / 1024
            delta_tx = (tx - self._last_net_tx) / 1024

            self._last_net_rx = rx
            self._last_net_tx = tx

            return max(0, delta_rx), max(0, delta_tx)

        except Exception as e:
            print("Network sampling error:", e)
            return 0.0, 0.0


    def _get_gfx_metrics(self):
        try:
            cmd = f"adb shell dumpsys gfxinfo {self.package_name} framestats"
            output = subprocess.check_output(cmd, shell=True).decode()
            jank_match = re.search(r"Janky frames: (\d+) \(([\d.]+)%\)", output)
            if jank_match:
                return float(jank_match.group(2))
            return 0.0
        except:
            return 0.0

    def _get_battery_temperature(self):
        try:
            result = subprocess.check_output(["adb", "shell", "dumpsys", "battery"]).decode("utf-8", errors="ignore")
            for line in result.splitlines():
                if "temperature:" in line.lower():
                    return int(line.split(":")[1].strip()) / 10.0
            return 0.0
        except:
            return 0.0

    def _get_phone_cpu_mem(self):
        try:
            # Run 'top' once in batch mode
            output = subprocess.check_output(
                f"adb shell top -n 1 -b",
                shell=True
            ).decode("utf-8", errors="ignore")

            # Find the line that contains our package name
            for line in output.splitlines():
                if self.package_name in line:
                    parts = line.split()
                    # CPU is usually in 8th column, memory in 5th
                    # Try to parse carefully
                    cpu_val = float(parts[8].replace('%',''))  # remove % if present
                    mem_str = parts[5]
                    mem_kb = self._parse_memory(mem_str)
                    return cpu_val, mem_kb
        except Exception as e:
            print("CPU/Memory sampling error:", e)
        # Default if anything fails
        return 0.0, 0.0


    def _sample_metrics(self):
        print(f"⏳ Monitoring for {self.package_name} to start...")
        app_started = False 

        while not self._stop_event.is_set():
            # 1. Check for the app's current CPU/Mem
            cpu, mem = self._get_phone_cpu_mem()
            rx , tx = self._get_network_usage()

            # 2. TRIGGER CHECK: If app is found, start recording everything
            if not app_started and (rx > 0 or tx > 0 or mem > 0 or cpu > 0):
                app_started = True
                print("🚀 App detected! Beginning data collection...")

            if app_started:
                # 3. RECORD ALL METRICS
                self.cpu_samples.append(cpu)
                self.mem_samples.append(mem)
                
                # Get and record battery temperature
                self.temp_samples.append(self._get_battery_temperature())
                
                # Get and record network deltas (KB)
                rx, tx = self._get_network_usage()
                self.net_rx_samples.append(rx)
                self.net_tx_samples.append(tx)
                
                # Get and record frame jank percentage
                self.jank_samples.append(self._get_gfx_metrics())
            
            # Interval set to 0.5 or 1.0 per your preference
            time.sleep(self.interval)
    def start(self):
        if self._thread is None:
            self._stop_event.clear()
            self._thread = threading.Thread(target=self._sample_metrics, daemon=True)
            self._thread.start()

    def stop(self):
        if self._thread and self._thread.is_alive():
            self._stop_event.set()
            self._thread.join()
            self._thread = None

    def get_metrics_summary(self):
        return {
            "cpu_avg": statistics.mean(self.cpu_samples) if self.cpu_samples else 0,
            "cpu_max": max(self.cpu_samples), 
            "mem_avg": statistics.mean(self.mem_samples), 
            "mem_max": max(self.mem_samples), 
            "temp_avg": statistics.mean(self.temp_samples), 
            "temp_max": max(self.temp_samples), 
            "temp_min": min(self.temp_samples), 
            "net_rx_avg_kb": statistics.mean(self.net_rx_samples) if self.net_rx_samples else 0, 
            "net_rx_max_kb": max(self.net_rx_samples) , 
            "net_tx_avg_kb": statistics.mean(self.net_tx_samples) if self.net_tx_samples else 0, 
            "net_tx_max_kb": max(self.net_tx_samples) , 
            "net_rx_total_kb": sum(self.net_rx_samples), 
            "net_tx_total_kb": sum(self.net_tx_samples), 
            "jank_avg": statistics.mean(self.jank_samples) if self.jank_samples else 0, 
            "jank_max": max(self.jank_samples) if self.jank_samples else 0, 
            "jank_sum": sum(self.jank_samples) if self.jank_samples else 0
        }

    def get_raw_samples(self):
          return { 
            "cpu_samples": self.cpu_samples.copy(), 
            "mem_samples": self.mem_samples.copy(), 
            "jank_samples": self.jank_samples.copy(),
            "temp_samples": self.temp_samples.copy(),
            "net_rx_samples": self.net_rx_samples.copy(),
            "net_tx_samples": self.net_tx_samples.copy(),
            "sample_count": len(self.cpu_samples)
        }    

    
        
