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
from post_trip import create_booking
from swipe import swipe_start_trip_custom
from swipe import swipe_start_trip_custom_locator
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
def incoming_trip():
    print("Starting performance sampling for app launch...")

    driver = None
    sampler = None
    raw_data = None
    metrics = None
    WAIT_TIMEOUT = 20

    try:
        # --- PHASE 1: APP LAUNCH ---
        print(f"🚀 Launching {APP_PACKAGE}...")
        driver, _ = init_driver() 
        try:
            # We wait for the first button to ensure the app is fully loaded before sampling
            driver_online_btn = WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Go online']"))
            )
            print("✅ App launched and ready for interaction.")

            driver_online_btn.click()

            # Handle the second step: "Go online without linking"
            link_btn = WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Go online without linking']"))
            )
            link_btn.click()
            
            # Wait to capture the performance impact of going online
            time.sleep(5) 
        except TimeoutException:
            print(f"Driver Already Online.")


        ###################################################################  Incoming Trip Notification ###########################################################################################################
          
      
        try:
            create_booking()
            time.sleep(1) 
            new_trip_refresh = WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[contains(@text,'Trip scanner')]"))
            )
            time.sleep(3)
        
        ##########################################################################################################################################################################################################
        except TimeoutException:
            print(f"Driver already in a trip")
        
  
        try:
        ################################################################################## Accept the Trip ###########################################################################################################
            trip_accept_button = WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Accept trip']"))
            )               
            trip_accept_button.click()
            time.sleep(10)
        ##############################################################################################################################################################################################################  
        except TimeoutException:
            print(f"Driver already in a trip")
        ################################################################################## Start Of Profiling ##########################################################################################################

        current_version = get_app_version(APP_PACKAGE)
        current_version_code = get_app_version_code(APP_PACKAGE)
        print(f"📱 Testing App Version: {current_version}")
        print(f"📱 Testing App Version: {current_version_code}")   
              
            # --- PHASE 2: PERFORMANCE SAMPLING STARTS HERE ---
        print("📊 Starting performance sampling for 'Ongoing Trip' ...")
        sampler = SamplerHelper(package_name=APP_PACKAGE, interval=1)
        sampler.start() 

        start_time = time.time()
        ###############################################################################################################################################################################################################


 
        ################################################################################### Start of Trip ########################################################################################################
        try:
            # Use a more flexible XPath. Sometimes text has hidden spaces.
            xpath = '//android.widget.TextView[contains(@text, "Arriving at pick up")]/following-sibling::android.view.View'
            swipe_start_trip_custom_locator(driver, AppiumBy.XPATH, xpath)
            time.sleep(10)
        except TimeoutException:    
            print(f"Driver already started the trip.")
        ##############################################################################################################################################################################################################  
        
        ################################################################################ End the Trip ################################################################################################################
        try:
          # 1. Click the 'On the way to drop' container
            on_the_way_to_drop = WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.presence_of_element_located((AppiumBy.XPATH,"//android.widget.TextView[contains(@text, 'On the way to drop')]/parent::*"))
            )
            on_the_way_to_drop.click()         
            end_trip_xpath = "//android.widget.TextView[contains(@text, 'On the way to drop')]/following-sibling::android.view.View"
            swipe_start_trip_custom_locator(driver, AppiumBy.XPATH, end_trip_xpath)
            time.sleep(15)
        except TimeoutException:    
            print(f"Driver Already End the trip")
        ##############################################################################################################################################################################################################
        
        ############################################################################# End the Trasaction #############################################################################################################
        try:
          # 1. Click the 'On the way to drop' container 
            transaction_xpath = "//android.widget.TextView[@text='LKR']/following-sibling::android.view.View[1]"
            swipe_start_trip_custom_locator(driver, AppiumBy.XPATH, transaction_xpath)
            time.sleep(10)
            Done = WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.presence_of_element_located((AppiumBy.XPATH,"//android.widget.TextView[@text='Done']"))
            )
            Done.click()
            time.sleep(5)
        except TimeoutException:    
            print(f"Driver Already Did the trasaction")

        ##############################################################################################################################################################################################################
      
        ############################################################################ End of Profiling #################################################################################################################
        end_time = time.time()
        print(f"✨ Accept Trip completed in {end_time - start_time:.2f}s")
       
        # Stop sampling and grab the data
        sampler.stop()
        metrics = sampler.get_metrics_summary()
        raw_data = sampler.get_raw_samples()
        ###############################################################################################################################################################################################################
    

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
            save_metrics_append_with_title(raw_data, metrics, app_version=current_version, app_version_code= current_version_code, title="Ongoing Trip PickMe Driver")           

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
    incoming_trip()