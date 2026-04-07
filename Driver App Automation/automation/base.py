import time
import subprocess
from appium import webdriver
from appium.options.common import AppiumOptions

APP_PACKAGE = "com.pickme.driver.staging"

def init_driver():
    """
    Initializes the Appium driver for the PickMe Passenger app.
    Force-stops the app first for a true cold launch.
    Returns the driver and start_time (for measuring launch duration).
    """
    app_package = "com.pickme.driver.staging"  # Change App Package
    app_activity = "com.pickme.driver.presentation.MainActivity"  # Change App Activity

    print(f"🧹 Clearing background processes for {app_package}...")
    subprocess.run(["adb", "shell", "am", "force-stop", app_package], check=True)
    time.sleep(2)

    desired_caps = {
        "platformName": "Android",
        "deviceName": "RRCWC01AMRY",  # Change Device
        "automationName": "UiAutomator2",
        "appPackage": app_package,
        "appActivity": app_activity,
        "noReset": True,
        "newCommandTimeout": 300,
        # --- FIXES FOR THE ACCESSIBILITY TIMEOUT ---
        # 1. Revert to XPath 1.0 (Faster and less resource intensive)
        "appium:enforceXPath1": True,
        # 4. Ensure permissions don't block the UI thread
        "appium:autoGrantPermissions": True
    }

    options = AppiumOptions()
    options.load_capabilities(desired_caps)

    # Start timing right before launching the app
    start_time = time.time()

    print("🚀 Launching the app via Appium...")
    driver = webdriver.Remote("http://127.0.0.1:4723", options=options)

    return driver, start_time

def get_battery_level(driver):
    """
    Gets battery level using the Appium 'mobile: batteryInfo' command.
    Falls back to ADB dumpsys if the Appium command fails.
    """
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
def reset_app_state(package_name):
    """Forcefully kills the app and verifies it is gone."""
    try:
        print(f"🛑 Sending SIGKILL to {package_name}...")
        # Force-stop kills the process tree and background services
        subprocess.run(["adb", "shell", "am", "force-stop", package_name], check=True)
        
        # Verify if the process ID still exists
        check = subprocess.run(["adb", "shell", "pidof", package_name], capture_output=True, text=True)
        if not check.stdout.strip():
            print(f"✅ {package_name} is completely stopped (no active PID).")
        else:
            print(f"⚠️ Process still alive at PID: {check.stdout.strip()}")
    except Exception as e:
        print(f"Error during hard stop: {e}")
   