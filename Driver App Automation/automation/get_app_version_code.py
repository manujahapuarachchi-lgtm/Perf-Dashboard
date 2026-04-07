import subprocess

def get_app_version_code(package_name):
    """
    Fetches ONLY the versionCode of the installed app using ADB.
    Example output: "860"
    """
    try:
        # Run the dumpsys command
        result = subprocess.check_output(
            ["adb", "shell", "dumpsys", "package", package_name], 
            universal_newlines=True,
            stderr=subprocess.STDOUT
        )
        
        for line in result.splitlines():
            # Look for the specific versionCode string
            if "versionCode=" in line:
                # 1. Split by 'versionCode=' to get the part after it
                # 2. Split by space and take the first element to ignore 'minSdk' etc.
                parts = line.split("versionCode=")
                if len(parts) > 1:
                    version_code = parts[1].split()[0].strip()
                    return version_code
                    
    except Exception as e:
        print(f"⚠️ Error fetching version code: {e}")
        
    return "Unknown"

# --- Usage ---
APP_PACKAGE = "com.pickme.passenger"
v_code = get_app_version_code(APP_PACKAGE)
print(f"🔢 Version Code: {v_code}")

