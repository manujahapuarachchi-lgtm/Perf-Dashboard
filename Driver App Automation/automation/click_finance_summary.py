###############################################Author : Manuja Hapuarachchi ################################################################
import time
import subprocess
from appium import webdriver
from appium.options.common import AppiumOptions
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException # Import for better error handling
from sampler_helper import SamplerHelper # Assumed to be available
from base import init_driver 
from base import APP_PACKAGE
from base import reset_app_state
from to_excel import save_metrics_append_with_title
from get_app_version import get_app_version
from get_app_version_code import get_app_version_code
#from Environment.Environment import init_driver
# --- Helper Function to Get Battery Level ---


  
def get_battery_level(driver):

    try:
        # Appium Mobile Command (Works for Appium Python Client v3+)
        info = driver.execute_script("mobile: batteryInfo")
        # 'level' is usually 0.0 to 1.0 (e.g., 0.95), so we multiply by 100
        return info.get('level', 0) * 100
    except Exception as e:
        print(f"Warning: Appium battery command failed ({e}). Falling back to ADB.")
        # Fallback to ADB if Appium command fails
        try:
            # Use 'dumpsys battery' to get the level
            result = subprocess.check_output(["adb", "shell", "dumpsys", "battery"]).decode("utf-8")
            for line in result.splitlines():
                if "level:" in line:
                    return int(line.split(":")[1].strip())
        except Exception as adb_e:
            print(f"Error: ADB battery command also failed: {adb_e}")
            return 0


# --- Main Test Execution Function ---
def click_financial_summary():
# --- 1. Initialize variables (Prevents UnboundLocalError) ---
    driver = None
    sampler = None
    raw_data = None
    metrics = None
    start_time_scenario = None

    try:
        # --- 2. STEP: APP LAUNCH ---
        print("🚀 Launching app... please wait.")
        driver, app_boot_time = init_driver() 
        
        # Wait for the app to be fully usable (Home Screen)
        time.sleep(15)
        WAIT_TIMEOUT = 50
        WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Go online']"))
        )
        print("🏠 Home Screen reached.")
        ##############################################################################################################################################

        current_version = get_app_version(APP_PACKAGE)
        current_version_code = get_app_version_code(APP_PACKAGE)
        print(f"📱 Testing App Version: {current_version}")
        print(f"📱 Testing App Version: {current_version_code}")

        # --- 3. STEP: START FINANCIAL SCENARIO METRICS ---
        print("📊 Starting performance sampling for Financial Summary scenario...")
        sampler = SamplerHelper(package_name=APP_PACKAGE, interval=1)
        sampler.start()
        
        start_time_scenario = time.time()
        start_battery = get_battery_level(driver)

        # --- 4. STEP: NAVIGATE TO FINANCIAL SUMMARY ---
        print("👉 Clicking User Profile...")
        profile_btn = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((AppiumBy.XPATH, "//android.view.View[@content-desc='User profile image url']"))
        )
        profile_btn.click()
        
        print("👉 Clicking Earnings button...")
        earning_btn = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@resource-id='earnings']/parent::android.view.View"))
        )
        earning_btn.click()

        # Wait for the Earnings/Summary page to actually load
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[contains(@text, 'Earnings')]"))
        )

        # --- 5. STEP: CAPTURE END METRICS ---
        end_time_scenario = time.time()
        actual_duration = end_time_scenario - start_time_scenario
        end_battery = get_battery_level(driver)

        print(f"✨ Financial Summary loaded in: {actual_duration:.2f} seconds")

        trip_earnings_btn = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@text='Trip earnings']/parent::android.view.View"))
        )
        time.sleep(2)

        trip_earnings_btn.click()
        Incentives_btn = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@text='Incentives']/parent::android.view.View"))
        )
        time.sleep(2)

        Incentives_btn.click()
        Other_btn = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@text='Other']/parent::android.view.View"))
        )
        time.sleep(2)

        Other_btn.click()
        time.sleep(5)

        # print(f"📉 Battery drop during scenario: {start_battery - end_battery:.2f}%")
        ##############################################################################################################################################

    except TimeoutException:
        print(f"Test failed: Element with ID not found within {WAIT_TIMEOUT} seconds.")
    except Exception as e:
        print("Error during app launch:", e)

    finally:
        # 1. Stop sampler first (if it exists)
        try:
            if 'sampler' in locals() and sampler:
                sampler.stop()
                metrics = sampler.get_metrics_summary()
                raw_data = sampler.get_raw_samples()
        except Exception as e:
            print(f"Warning: Sampler stop failed: {e}")

        # 2. Quit driver safely
        try:
            if driver:
                driver.quit()
                print("App closed.")
        except Exception as e:
            print(f"Warning: Driver quit failed: {e}")

        try:
            print(f"🧹 Performing post-test reset for {APP_PACKAGE}...")
            reset_app_state(APP_PACKAGE)
            print("✨ App data cleared successfully.")
        except Exception as e:
            print(f"Warning: Could not reset app state: {e}")    

        if 'metrics' in locals() and metrics:
            save_metrics_append_with_title(raw_data, metrics, app_version=current_version, app_version_code= current_version_code, title="Click Financial Summary PickMe Driver")       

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
    click_financial_summary()