import requests
from datetime import datetime

# ─────────────────────────────────────────────────────────────
# CONSTANTS  (original Java names — values from stage.properties)
# ─────────────────────────────────────────────────────────────
CORE_API_BASE_URL                  = "core_Booking_Creator_Base_URI"
CORE_API_LOCATION_SERVICE_BASE_URL = "core_Location_Service_Base_URI"
REARCH_CORE_BOOKING_CREATOR        = "/v1/bookings"
REARCH_CORE_GET_PICKUP_REGIONS     = "/geo/regions"
TENANT_ID_SNAKE                    = "tenant_id"
X_TENANT_ID                        = "X-Tenant-ID"

# ─────────────────────────────────────────────────────────────
# REAL VALUES  (from stage.properties)
# ─────────────────────────────────────────────────────────────
BASE_URL             = "http://booking-creator.int.stage-mytaxi.com:8080"
LOCATION_SERVICE_URL = "http://location-service.int.stage-mytaxi.com:8080"
TENANT_ID            = "t0001"

# ─────────────────────────────────────────────────────────────
# TEST DATA  (row 2 from CSV — MagaOne pickup)
# ─────────────────────────────────────────────────────────────
MODULE           = 1
SERVICE_CODE     = "RIDES"
PASSENGER_ID     = 4270904
DRIVER_ID        = 0
VEHICLE_MODEL    = 2
PICKUP_ADDRESS   = "MagaOne"
PICKUP_LATITUDE  = 6.8870063
PICKUP_LONGITUDE = 79.88357
DROP_ADDRESS     = "Automation"
DROP_LATITUDE    = 7.039666840635853
DROP_LONGITUDE   = 79.88804609166327
COMPANY_ID       = 0
BRAND_MODEL_ID   = 0
COLOR_ID         = 0
LANGUAGE_ID      = 0
PAYMENT_METHOD   = 1
CORPORATE_ID     = 1
DEPARTMENT_ID    = 0
IS_BOOK_LATER    = 0
REMARK           = "Test_Automation"
DRIVER_NOTES     = "test_Driver_Note"
PACKAGE_ID       = 0
SEAT_REQUIREMENT = 1
BIDDING          = False
PROMO_CODE       = ""


# ─────────────────────────────────────────────────────────────
# STEP 1 — Get region IDs  (mirrors getPickUp_RegionIds.getRegions)
# ─────────────────────────────────────────────────────────────
def get_regions():
    url     = LOCATION_SERVICE_URL + REARCH_CORE_GET_PICKUP_REGIONS
    headers = {X_TENANT_ID: TENANT_ID}
    params  = {"lat": PICKUP_LATITUDE, "lon": PICKUP_LONGITUDE}

    try:
        response = requests.get(url, headers=headers, params=params, timeout=15)
        response.raise_for_status()
        regions = response.json().get("data", {})
        print(f"✅ Regions fetched: {regions}")
        return regions
    except requests.RequestException as e:
        # print(f"⚠️  Could not fetch regions: {e}. Using empty dict.")
        return {}


# ─────────────────────────────────────────────────────────────
# STEP 2 — Create booking  (mirrors createNewBookingWithValidTenant)
#           Triggers incoming trip notification on driver app.
# ─────────────────────────────────────────────────────────────
def create_booking():
    pickup_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    regions     = get_regions()

    payload = {
        "module":           MODULE,
        "service_code":     SERVICE_CODE,
        "special_note":     "",
        "passenger_id":     PASSENGER_ID,
        "bidding":          BIDDING,
        "driver_id":        DRIVER_ID,
        "vehicle_model":    VEHICLE_MODEL,
        "pickup_time":      pickup_time,
        "regions":          regions,
        "promo_code":       PROMO_CODE,
        "payment_method":   PAYMENT_METHOD,
        "corporate_id":     CORPORATE_ID,
        "department_id":    DEPARTMENT_ID,
        "is_book_later":    IS_BOOK_LATER,
        "remark":           REMARK,
        "driver_notes":     DRIVER_NOTES,
        "seat_requirement": SEAT_REQUIREMENT,
        "extras":           [],
        "pickup": {
            "address":   PICKUP_ADDRESS,
            "latitude":  PICKUP_LATITUDE,
            "longitude": PICKUP_LONGITUDE,
        },
        "drop": {
            "address":   DROP_ADDRESS,
            "latitude":  DROP_LATITUDE,
            "longitude": DROP_LONGITUDE,
        },
        "filters": {
            "company_id":     COMPANY_ID,
            "brand_model_id": BRAND_MODEL_ID,
            "color_id":       COLOR_ID,
            "language_id":    LANGUAGE_ID,
        },
        "package": {
            "package_id":      PACKAGE_ID,
            "package_details": None,
        },
    }

    headers = {
        X_TENANT_ID:    TENANT_ID,
        "Content-Type": "application/json",
    }

    url = BASE_URL + REARCH_CORE_BOOKING_CREATOR

    print(f"\n🚀 POST {url}")
    response = requests.post(url, json=payload, headers=headers, timeout=30)
    print(f"   Status : {response.status_code}")
    print(f"   Body   : {response.text}")

    assert response.status_code == 201, (
        f"❌ Expected 201 but got {response.status_code}: {response.text}"
    )

    trip_id = response.json()["data"]["trip_id"]
    print(f"\n✅ Booking created! trip_id = {trip_id}")
    print("🔔 Driver app should now receive the incoming trip notification.")
    return trip_id


# ─────────────────────────────────────────────────────────────
# USAGE — paste into click_driver_online()
# ─────────────────────────────────────────────────────────────
# from create_booking import create_booking
#
# ######## Incoming Trip Notification #########
# trip_id = create_booking()
# #############################################

if __name__ == "__main__":
    trip_id = create_booking()
    print(f"\n🎯 Done. trip_id = {trip_id}")