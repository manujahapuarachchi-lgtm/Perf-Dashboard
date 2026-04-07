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
from selenium.common.exceptions import TimeoutException, NoSuchElementException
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
        ##########################################################################################################
        # --- Wait for the "Food" button to appear ---
        WAIT_TIMEOUT = 20
        food_icon = WebDriverWait(driver, WAIT_TIMEOUT).until(
              EC.visibility_of_element_located((AppiumBy.XPATH, "//android.view.View[@content-desc='Food']"))
        )

        # --- Click "Food" ---
        print("Clicking on 'Food'...")
        
        food_icon.click()

        # --- Wait for food screen to fully load ---
        try:
          WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Food']"))
        )
            
        except TimeoutException:
            print("Warning: Food screen did not fully load in expected time.")

        

        try:
            # Short wait (3-5 seconds) because if it's not there, we don't want to hang
            view_cart_btn = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[contains(@text,'LKR')]/following-sibling::android.widget.ImageView[@content-desc='image description']"))
            )
            print("🛒 Existing items found in cart. Clearing now...")
            view_cart_btn.click()

            # Wait for "Clear Cart" text/button inside the cart screen
            clear_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@text='Clear Cart']"))
            )
            clear_btn.click()
            
            # If there is a confirmation popup (e.g., "Are you sure?"), handle it here:
            try:
                confirm_yes = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@text='Clear Cart']"))
            )
                confirm_yes.click()
            except NoSuchElementException:
                pass # No confirmation popup
                
            print("✅ Cart cleared. Returning to Food home...")
            time.sleep(1) 
            # Depending on the app, clearing might auto-redirect or require a 'Back' press
            # driver.back() 

        except TimeoutException:
            print("✅ Cart is already empty. Proceeding...")    

       
        size = driver.get_window_size()
        start_x = size['width'] / 2
        start_y = size['height'] * 0.9  # Start near the bottom
        end_y = size['height'] * 0.0    # Swipe up to the top
        
        print("📜 Scrolling down to reveal more content...")
        driver.swipe(start_x, start_y, start_x, end_y, 800) # 800ms duration
        time.sleep(2)
      

        ##########################################################################################################
         # --- Start metrics sampling just before click Outlet---
       

        WAIT_TIMEOUT = 20
        banner_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
              EC.visibility_of_element_located((AppiumBy.XPATH, "(//android.view.View[@content-desc='banner image'])[1]"))
        )

        # --- Click "Outlet" ---
        print("Clicking on 'Banner'...")
        
        banner_element.click()
       
        # --- Wait for food screen to fully load ---
        try:
            outlet_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
              EC.visibility_of_element_located((AppiumBy.XPATH, "//android.widget.ImageView[@content-desc='outlet info']"))
        )
            
        except TimeoutException:
            print("Warning: Outlet screen did not fully load in expected time.")


               
        size = driver.get_window_size()
        start_x = size['width'] / 2
        start_y = size['height'] * 0.8  # Start near the bottom
        end_y = size['height'] * 0.3   # Swipe up to the top
        
        print("📜 Scrolling down to reveal more content...")
        driver.swipe(start_x, start_y, start_x, end_y, 800) # 800ms duration
        time.sleep(2)

        
        ##########################################################################################################



        try:             
            add_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.visibility_of_element_located((AppiumBy.XPATH, "(//android.widget.TextView[@text='Add +'])[1]"))
            )

            # --- Click "Add" ---
            print("Clicking on 'Add'...")
            
            add_element.click()
            add_element_2 = WebDriverWait(driver, 5).until(  # Short timeout
                EC.visibility_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Add']"))
            )
            print("✅ 'Add Two' button found. Clicking...")
            add_element_2.click()
        except TimeoutException:
            print("⚠️ 'Add Two' button not found. Skipping...")
            # Continue to next step (View Cart)



        view_cart_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
              EC.visibility_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[contains(@text,'LKR')]/following-sibling::android.widget.ImageView[@content-desc='image description']"))
        )
 
        # --- Click "View Cart" ---
        print("Clicking on 'View Cart'...")
        
        view_cart_element.click()
        
          # --- Capture battery after click ---
        end_battery = get_battery_level(driver)

        ##########################################################################################################


        size = driver.get_window_size()
        for i in range(4):  # More swipes for long lists
            size = driver.get_window_size()
            start_x = size['width'] / 2
            start_y = size['height'] * 0.8  # Start near the bottom
            end_y = size['height'] * 0.2    # Swipe up to the top
            
            print("📜 Scrolling down to reveal more content...")
            driver.swipe(start_x, start_y, start_x, end_y, 800) # 800ms duration
            time.sleep(2)
        print("✅ Reached absolute bottom")

        confirm_delivery_location_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
              EC.visibility_of_element_located((AppiumBy.XPATH,"//android.widget.TextView[@text='Confirm delivery location']"))
        )
 
        # --- Click "View Cart" ---
        print("Clicking on 'Confirm delivery location'...")
        
        confirm_delivery_location_element.click()


        try:
          WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((AppiumBy.XPATH, "//android.widget.TextView[@text='Confirm']"))
        )
            
        except TimeoutException:
            print("Warning: Confirmation screen did not fully load in expected time.")


        ##########################################################################################################

        
        print("Waiting for Confirm button...")
        confirm_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
            EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@text='Confirm']"))
        )

        # NOW start precise timing + sampling
        current_version = get_app_version(APP_PACKAGE)
        current_version_code = get_app_version_code(APP_PACKAGE)
        print(f"📱 Testing App Version: {current_version}")
        print(f"📱 Testing App Version: {current_version_code}")

        sampler = SamplerHelper(package_name=APP_PACKAGE, interval=1)
        sampler.start()
        start_battery = get_battery_level(driver)   
        confirm_delivery_start = time.time()

        print("Clicking on 'Confirm delivery location'...")
        confirm_element.click()


        try:
            skip_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.element_to_be_clickable((AppiumBy.XPATH, "	//android.widget.TextView[@text='Skip']"))
        )
            
        except TimeoutException:
            print("Warning: Skip screen did not fully load in expected time.")


        skip_element.click()   


        try:
            skip_element = WebDriverWait(driver, WAIT_TIMEOUT).until(
                EC.element_to_be_clickable((AppiumBy.XPATH, "//android.widget.TextView[@text='Clear Cart']"))
        )
            
        except TimeoutException:
            print("Warning: place order screen did not fully load in expected time.")

        
        size = driver.get_window_size()
        for i in range(3):  # More swipes for long lists
            size = driver.get_window_size()
            start_x = size['width'] / 2
            start_y = size['height'] * 0.8  # Start near the bottom
            end_y = size['height'] * 0.2    # Swipe up to the top
            
            print("📜 Scrolling down to reveal more content...")
            driver.swipe(start_x, start_y, start_x, end_y, 800) # 800ms duration
            time.sleep(2)    
 
        confirm_delivery_end = time.time()
        confirm_delivery_duration = confirm_delivery_end - confirm_delivery_start
        print(f"🚀 Confirm Click Duration: {confirm_delivery_duration:.2f} seconds")

        ##########################################################################################################

      

    except Exception as e:
        print("❌ Error during click confirm and metrics collection:", e)

    finally:
        if driver:
            driver.quit()
            print("App closed.")

        if sampler:
            sampler.stop()
            metrics = sampler.get_metrics_summary()
            raw_data = sampler.get_raw_samples()


            if 'metrics' in locals() and metrics:
                save_metrics_append_with_title(raw_data, metrics, app_version= current_version, app_version_code= current_version_code, title="Click Confirm:Food PickMe Passenger")      

            # ==================== 1. FIRST: Raw Row Data ====================
            print("\n📊 Raw Sample Data (per-second during confirm delivery location):")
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