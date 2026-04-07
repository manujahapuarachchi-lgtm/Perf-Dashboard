import time
import subprocess
from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from sampler_helper import SamplerHelper
from base import init_driver
from base import APP_PACKAGE
from base import reset_app_state
from to_excel import save_metrics_append_with_title
from get_app_version import get_app_version
from get_app_version_code import get_app_version_code

# --- Helper Function to Get Battery Level ---
def get_battery_level(driver):
    try:
        info = driver.execute_script("mobile: batteryInfo")
        return info.get('level', 0) * 100
    except Exception as e:
        print(f"Warning: Appium battery command failed ({e}). Falling back to ADB.")
        try:
            result = subprocess.check_output(["adb", "shell", "dumpsys", "battery"]).decode("utf-8")
            for line in result.splitlines():
                if "level:" in line:
                    return int(line.split(":")[1].strip())
        except Exception as adb_e:
            print(f"Error: ADB battery command also failed: {adb_e}")
            return 0

# --- Main Function to Click "Food" and Collect Metrics ---
def click_rides_and_get_metrics():
    print("🧹 Clearing background processes for com.pickme.passenger...")
    driver = None
    sampler = None

    try:
        print("🚀 Launching the app via Appium...")
        driver, _ = init_driver()
        print("App launched. Waiting for UI to be ready...")

        # --- Wait for the "food" button to appear ---
        WAIT_TIMEOUT = 20
        food_icon = WebDriverWait(driver, WAIT_TIMEOUT).until(
              EC.visibility_of_element_located((AppiumBy.XPATH, "//android.view.View[@content-desc='Food']"))
        )


        # --- Start metrics sampling just before click ---
        
        current_version = get_app_version(APP_PACKAGE)
        current_version_code = get_app_version_code(APP_PACKAGE)
        print(f"📱 Testing App Version: {current_version}")
        print(f"📱 Testing App Version: {current_version_code}")

        sampler = SamplerHelper(package_name=APP_PACKAGE,interval=1)
        sampler.start()
        start_battery = get_battery_level(driver)

        # --- Click "food" ---
        print("Clicking on 'Food'...")
        food_click_start = time.time()
        food_icon.click()

        # --- Wait for food screen to fully load ---
        try:
          WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Food']"))
        )
            
        except TimeoutException:
            print("Warning: Food screen did not fully load in expected time.")

        size = driver.get_window_size()
        start_x = size['width'] / 2
        start_y = size['height'] * 0.9  # Start near the bottom
        end_y = size['height'] * 0.0    # Swipe up to the top
        
        print("📜 Scrolling down to reveal more content...")
        driver.swipe(start_x, start_y, start_x, end_y, 800) # 800ms duration
        time.sleep(2)    

        food_click_end = time.time()
        food_duration = food_click_end - food_click_start
        print(f"🚀 Food Click Duration: {food_duration:.2f} seconds")

        # --- Capture battery after click ---
        end_battery = get_battery_level(driver)

    except Exception as e:
        print("❌ Error during Food click and metrics collection:", e)

    finally:
        if driver:
            driver.quit()
            print("App closed.")

        if sampler:
            sampler.stop()
            metrics = sampler.get_metrics_summary()
            raw_data = sampler.get_raw_samples()

            if 'metrics' in locals() and metrics:
                save_metrics_append_with_title(raw_data, metrics, app_version=current_version, app_version_code= current_version_code, title="Click Food PickMe Passenger") 

            # ==================== 1. FIRST: Raw Row Data ====================
            print("\n📊 Raw Sample Data (per-second during launch):")
            if raw_data['sample_count'] == 0:
                print("   No samples collected.")
            else:
                print(f"   Total samples: {raw_data['sample_count']}")
                print("   Index | CPU (%) | Memory (KB) | UI Jank | Temp | RX (KB/s) | TX (KB/s)")
                print("   ------|---------|-------------|---------|------|-----------|----------")
                for i in range(raw_data['sample_count']):
                    cpu = raw_data['cpu_samples'][i]
                    mem = raw_data['mem_samples'][i]
                    jank = raw_data['jank_samples'][i]
                    temp= raw_data['temp_samples'][i]
                    rx = raw_data['net_rx_samples'][i]
                    tx = raw_data['net_tx_samples'][i]
                    print(
                            f"   {i:>5} | "
                            f"{cpu:>7.2f} | "
                            f"{mem:>11,.0f} | "
                            f"{jank:>7.1f} | "
                            f"{temp:>4.1f} | "
                            f"{rx:>9.2f} | "
                            f"{tx:>8.2f}"
                        )

            # ==================== 2. SECOND: Averages and Max ====================
            print("\n✅ Performance Summary (Averages & Peaks):")
            print(f"   • CPU    → Avg: {metrics['cpu_avg']:.2f}%        \n   • CPU    → Max: {metrics['cpu_max']:.2f}%")
            print(f"   • Memory → Avg: {metrics['mem_avg']:.2f} KB      \n   • Memory → Max: {metrics['mem_max']:.2f}KB")
            print(f"   • UI Jank→ Avg: {metrics['jank_avg']:.2f} %      \n   • UI Jank→ Max: {metrics['jank_max']:.2f} %    ")
            print(f"   • Temp   → Avg: {metrics['temp_avg']:.1f}°C      \n   • Temp   → Max: {metrics['temp_max']:.1f}°C  \n   • Temp   → Min: {metrics['temp_min']:.1f}°C")
            print(f"   • Network calls Received    → Avg: {metrics['net_rx_avg_kb']:.1f}KB/s \n   • Network calls Received    → Max: {metrics['net_rx_max_kb']:.1f}KB/s  \n   • Network calls Received    → Total: {metrics['net_rx_total_kb']:.1f}KB ")
            print(f"   • Network calls Transmitted → Avg: {metrics['net_tx_avg_kb']:.1f}KB/s  \n   • Network calls Transmitted → Max: {metrics['net_tx_max_kb']:.1f}KB/s  \n   • Network calls Transmitted → Total: {metrics['net_tx_total_kb']:.1f}KB ")

if __name__ == "__main__":
    reset_app_state(APP_PACKAGE)
    click_rides_and_get_metrics()