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
def app_launch_with_metrics():

    try:

        ######################################################################################################################## App Launch Unregistered
        driver, start_time = init_driver()
        
        print("App launching... Waiting for UI to be ready...")
        
     
       

        # 2. EXPLICIT WAIT for a specific, fully-loaded UI element
        WAIT_TIMEOUT = 30
        rides_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located(
                (AppiumBy.XPATH, "//android.widget.TextView[@text='Select your language']")
            )
        )
        
       
        
        print("UI element found! App is loaded.")
       
        #########################################################################################################################

        print("Starting performance sampling for Login With OTP ...")

        sampler = SamplerHelper(package_name=APP_PACKAGE ,interval=1)

        sampler.start()
        login_start = time.time()
         
        # 1. Capture Initial Battery Level
        start_battery = get_battery_level(driver)
         # print(f"🔋 Battery Start: {start_battery}%")

        ####################################################################################################################### Click Language
 
        WAIT_TIMEOUT = 20

        language_xpath = "//android.view.View[@resource-id='language_english']/android.widget.Button"

        language = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.element_to_be_clickable((AppiumBy.XPATH, language_xpath))
        )
       
        print("Clicking Preferd Language ...")
        language.click()
        
        #######################################################################################################################

        
        ####################################################################################################################### Enter Driver ID
        # Wait timeout
        WAIT_TIMEOUT = 20

        # XPath: find the EditText that is near the TextView with your label
        driverid_xpath = "//android.widget.EditText[@resource-id='your_number']"

        # Wait for it to be visible
        driver_id_field = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, driverid_xpath))
        )

        # Enter the driver ID
        driver_id_field.send_keys("218834")

        
        Next = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@text='Next']"))
        )
       
        print("Clicking Next Button ...")
        Next.click()
        
        #######################################################################################################################

        ####################################################################################################################### Get OTP 

        #######################################################################################################################

        login_end = time.time()
        login_duration = login_end - login_start

        print(f"🚀 Actual App Launch Duration: {login_duration:.2f} seconds")

        # 4. Capture End Battery Level
        time.sleep(3) # Wait a little to capture stable metrics
        end_battery = get_battery_level(driver)
        
        #print(f"🔋 Battery End: {end_battery}%")
        #print(f"📉 Battery Consumed: {start_battery - end_battery:.2f}%")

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

        # try:
        #     print(f"🧹 Performing post-test reset for {APP_PACKAGE}...")
        #     reset_app_state(APP_PACKAGE)
        #     print("✨ App data cleared successfully.")
        # except Exception as e:
        #     print(f"Warning: Could not reset app state: {e}")    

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
    app_launch_with_metrics()