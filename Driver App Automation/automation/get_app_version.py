import subprocess

def get_app_version(package_name):
    """
    Fetches the version name of the installed app using ADB.
    Equivalent to: adb shell dumpsys package <package_name> | findstr "versionName"
    """
    try:
        # We run the dumpsys command directly via subprocess
        # universal_newlines=True ensures the output is a string, not bytes
        result = subprocess.check_output(
            ["adb", "shell", "dumpsys", "package", package_name], 
            universal_newlines=True,
            stderr=subprocess.STDOUT
        )
        
        # We look for the line containing 'versionName'
        for line in result.splitlines():
            if "versionName=" in line:
                # Example line: "    versionName=6.1.0"
                # .strip() removes whitespace, .split("=")[1] gets the value after '='
                return line.strip().split("=")[1]
                
    except subprocess.CalledProcessError:
        print(f"❌ Error: Package '{package_name}' not found on the device.")
        return "Not Installed"
    except Exception as e:
        print(f"⚠️ Unexpected error fetching version: {e}")
        return "Unknown"

# --- Usage Example for your Excel logic ---
APP_PACKAGE = "com.pickme.passenger"
version = get_app_version(APP_PACKAGE)

# When you prepare your data for Excel:
excel_data = {
    "App Version": [version],
    "Net TX Avg (KB/s)": [10.5], # Your metric variable here
}

print(f"Verified App Version: {version}")

