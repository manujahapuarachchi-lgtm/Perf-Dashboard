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
from base import DROP_LOCATION
from base import PICK_LOCATION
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

# --- Main Function to Click "Rides" and Collect Metrics ---

def click_confirm_pickup_and_get_metrics():
    print("🧹 Clearing background processes for com.pickme.passenger...")
    driver = None
    sampler = None

    try:
        print("🚀 Launching the app via Appium...")
        driver, _ = init_driver()
        print("App launched. Waiting for UI to be ready...")

        # --- Wait for the "Rides" button to appear ---
        WAIT_TIMEOUT = 20
        rides_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.ACCESSIBILITY_ID, "Rides"))
        )

        # --- Click "Rides" ---
        print("Clicking on 'Rides'...")
        rides_click_start = time.time()
        rides_element.click()

        # --- Wait for Rides screen to fully load ---
        try:
          WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((AppiumBy.XPATH, "//android.view.View[@resource-id='favorite']"))
        )
            
        except TimeoutException:
            print("Warning: Rides screen did not fully load in expected time.")


         # --- Start metrics sampling just before click ---
       
        start_battery = get_battery_level(driver)

        rides_click_end = time.time()
        rides_duration = rides_click_end - rides_click_start
        # print(f"🚀 Rides Click Duration: {rides_duration:.2f} seconds")

        # --- Capture battery after click ---
        end_battery = get_battery_level(driver)

       

        ##########################################################################

        # --- 2. Handle Pickup Location (Screenshot 1) ---
        print("Locating 'Your Location' pickup field...")

      
        pickup_field = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Your Location']"))
        )
        print("Found pickup field. Clicking to open search...")
        pickup_field.click()

        # --- 2. Handle Pickup Location (Updated for Yala National Park) ---
        print("Locating second  pickup field...")

        # Find the EditText field using the text from your screenshot
        pickup_field_second = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.EditText[@text='Your Location']"))
        )
        
        print("Found second pickup field. Entering 'Yala National Park'...")
        
        # Click to focus

      
        pickup_field_second.click()
        
        # Clear the existing text (important if 'Location Fetched' is persistent)
        pickup_field_second.clear()
        
        # Send the new location
        pickup_field_second.send_keys(PICK_LOCATION)

        Pick_location = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, "(//android.widget.TextView[@text='Yala National Park'])"))
        )
        print("Found Pick up Location...")
        Pick_location.click()
        

        # Optional: Hide keyboard or press Enter if the app doesn't auto-search
        # driver.press_keycode(66) # 66 is the Enter keycode for Android

        ############################################################################

        print("Locating 'Where are you going? ' drop field...")

      
        pickup_field = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Where are you going?']"))
        )
        print("Found drop field. Clicking to open search...")
        pickup_field.click()

        print("Locating 'Where are you going? ' second drop field...")

        drop_field_second = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, '//android.widget.EditText[.//android.widget.TextView[@text="Where are you going?"]]'))
        )
    
        print("Found second drop field. Entering 'Wilpattu National Park'...")
        drop_field_second.click()
        drop_field_second.clear()

        drop_field_second.send_keys(DROP_LOCATION)

        Drop_location = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Wilpattu National Park']"))
        )
        print("Found Pick up Location...")
        Drop_location.click()
        
        

        #############################################################################

       
       

        book_now= WebDriverWait(driver, 30).until(
            EC.visibility_of_element_located((AppiumBy.XPATH, "//android.view.View[@resource-id='bookNow']/android.widget.Button"))
        )

        print("Found Book Now button. Clicking...")
        book_now.click()

        try:
            continue_btn_parent = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable(
                    (AppiumBy.XPATH, "//android.widget.TextView[@text='Continue without paying']/parent::android.view.View")
                )
            )
            print("Popup detected. Clicking 'Continue without paying'...")
            continue_btn_parent.click()
        except TimeoutException:
            print("No 'Continue without paying' popup appeared. Proceeding normally.")
                


        try:
          WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@text='Confirm your pickup']"))
        )
            
        except TimeoutException:
            print("Warning: Confirm picup screen did not fully load in expected time.")
        
       
       

       
        #############################################################################

        current_version = get_app_version(APP_PACKAGE)
        current_version_code = get_app_version_code(APP_PACKAGE)
        print(f"📱 Testing App Version: {current_version}")
        print(f"📱 Testing App Version: {current_version_code}")

        sampler = SamplerHelper(package_name=APP_PACKAGE ,interval=1)
        sampler.start()
        click_confirm_pickup_start = time.time()

        click_confirm_pickup= WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, '//android.widget.TextView[@text="CONFIRM PICKUP"]'))
        )
        print("Found Confirm Pickup button. Clicking...")
        click_confirm_pickup.click()

        try:
          WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((AppiumBy.XPATH, "	//android.widget.TextView[@text='Cancel']"))
          )
          print("Found Cancel button...")
            
        except TimeoutException:
            print("Warning: Cancel screen did not fully load in expected time.")

        click_confirm_pickup_end = time.time()
        print(f"🚀 Click Confirm Pickup Duration: { click_confirm_pickup_end  - click_confirm_pickup_start:.2f} seconds")

        #############################################################################

        click_cancel= WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Cancel']"))
        )
        print("Found Cancel button . Clicking...")
        click_cancel.click()


        #############################################################################

    except Exception as e:
        print("❌ Error during book now and metrics collection:", e)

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
                driver.terminate_app(APP_PACKAGE)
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
            save_metrics_append_with_title(raw_data, metrics, app_version=current_version, app_version_code= current_version_code, title="Confirm Pickup:Rides PickMe Passenger")     


    # ==================== 1. FIRST: Raw Row Data ====================
    print("\n📊 Raw Sample Data (per-second during click confirm pick up):")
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
    print(f"   • Network calls Received    → Avg: {metrics['net_rx_avg_kb']:.1f}KB/s   \n   • Network calls Received    → Max: {metrics['net_rx_max_kb']:.1f}KB/s   \n   • Network calls Received    → Total: {metrics['net_rx_total_kb']:.1f}KB ")
    print(f"   • Network calls Transmitted → Avg: {metrics['net_tx_avg_kb']:.1f}KB/s   \n   • Network calls Transmitted → Max: {metrics['net_tx_max_kb']:.1f}KB/s   \n   • Network calls Transmitted → Total: {metrics['net_tx_total_kb']:.1f}KB ")
if __name__ == "__main__":
    reset_app_state(APP_PACKAGE)
    click_confirm_pickup_and_get_metrics()