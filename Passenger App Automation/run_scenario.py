import yaml
import subprocess
import os
import sys

# =================== Helper Functions ===================

def safe_print(text):
    """Safe print that handles Windows Unicode issues"""
    try:
        print(text)
    except UnicodeEncodeError:
        safe_text = text.encode('ascii', 'replace').decode('ascii')
        print(safe_text)

# =================== Runner Function ===================

def run_scenario_from_yaml(yaml_path, base_dir):
    """Run all steps from a single YAML scenario"""
    if not os.path.exists(yaml_path):
        safe_print(f"❌ Error: YAML file '{yaml_path}' not found.")
        return

    with open(yaml_path, 'r', encoding='utf-8') as file:
        scenario = yaml.safe_load(file)

    safe_print(f"\n>>> Running scenario: {scenario.get('scenario_name', 'Unnamed Scenario')}")
    safe_print("=" * 50)

    for step in scenario['steps']:
        step_name = step['name']
        # Resolve automation script path relative to project root
        script_path = os.path.join(base_dir, step['automation_script'])

        if not os.path.exists(script_path):
            safe_print(f"❌ Error: Script '{script_path}' for step '{step_name}' not found.")
            continue

        safe_print(f">>> Executing step '{step_name}'...")
        try:
            subprocess.run(
                ['python', script_path],
                capture_output=False,  # Live output
                text=True,
                check=True
            )
            safe_print(f"✅ Step '{step_name}' completed successfully.")
        except subprocess.CalledProcessError as e:
            safe_print(f"❌ Error executing step '{step_name}': Exit Code {e.returncode}")
        except Exception as e:
            safe_print(f"❗ Unexpected error in step '{step_name}': {e}")

        safe_print("-" * 50)

# =================== YAML Collector ===================

def collect_yaml_files(paths):
    """Collect YAML files from a list of paths (files or directories)"""
    yaml_files = []
    for path in paths:
        if os.path.isdir(path):
            for file in os.listdir(path):
                if file.endswith(('.yml', '.yaml')):
                    yaml_files.append(os.path.join(path, file))
        elif os.path.isfile(path) and path.endswith(('.yml', '.yaml')):
            yaml_files.append(path)
        else:
            safe_print(f"⚠️ Skipping invalid path: {path}")
    return yaml_files

# =================== Main ===================

if __name__ == "__main__":
    # Fix Windows console encoding
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding='utf-8')
            sys.stderr.reconfigure(encoding='utf-8')
        except:
            os.system('chcp 65001 > nul')

    # Project root directory
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    # Get paths from command-line arguments
    args = sys.argv[1:]

    # Default: use the 'scenarios' folder in project root
    if not args:
        args = [os.path.join(BASE_DIR, 'scenarios')]

    yaml_files = collect_yaml_files(args)

    if not yaml_files:
        safe_print("❌ No valid YAML files found. Exiting.")
        sys.exit(1)

    # Run each YAML file one by one
    for yaml_file in yaml_files:
        safe_print(f"\n🚀 Starting YAML: {yaml_file}")
        safe_print("=" * 60)
        run_scenario_from_yaml(yaml_file, BASE_DIR)
