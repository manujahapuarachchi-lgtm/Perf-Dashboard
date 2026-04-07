from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

def swipe_start_trip_custom(driver, element):
    # Get element coordinates
    element_x = element.location['x']
    element_y = element.location['y']
    width = element.size['width']
    height = element.size['height']

    # Calculate points: Swipe from left to right across the middle of the element
    start_x = int(element_x + 10)
    start_y = int(element_y + (height // 2))
    end_x = int(element_x + width - 10)
    end_y = start_y

    # Use the standard driver.swipe (duration is in milliseconds)
    # This is more stable than manual ActionBuilder sequences
    driver.swipe(start_x, start_y, end_x, end_y, 1000)

def swipe_start_trip_custom_locator(driver, by, value):
    try:
        # Wait up to 10 seconds for the slider to actually appear
        element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((by, value))
        )
        swipe_start_trip_custom(driver, element)
        print(f"✅ Successfully swiped: {value}")
    except (TimeoutException, NoSuchElementException):
        # We catch both here and print a helpful message
        print(f"⚠️ Could not find swipe element {value}. Skipping swipe.")