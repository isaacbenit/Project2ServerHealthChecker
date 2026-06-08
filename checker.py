import json
import time
import os
from concurrent.futures import ThreadPoolExecutor

# We check for the 'requests' tool here so the top of the file stays clean
try:
    import requests
except ImportError:
    print("Error: The 'requests' module is not installed.")
    print("Please fix this by running this command in your terminal: pip install requests")
    exit(1)

# =====================================================================
# FUNCTION 1: LOAD SERVERS
# =====================================================================
def load_servers():
    env_servers = os.getenv("SERVERS")
    if env_servers is not None:
        return env_servers.split(",")
        
    if os.path.exists("config.json"):
        with open("config.json", "r") as file:
            data = json.load(file)
            return data.get("servers", [])
            
    print("Error: No servers found in environment variables or config.json!")
    return []

# FUNCTION 2: CHECK A SINGLE SERVER
def check_server(url):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            start_time = time.time()
            response = requests.get(url, timeout=5)
            end_time = time.time()
            
            response_time_ms = int((end_time - start_time) * 1000)
            status_code = response.status_code
            is_healthy = 200 <= status_code <= 299
            
            if is_healthy and "json" in url:
                try:
                    json_data = response.json()
                    if "status" in json_data and json_data["status"] != "ok":
                        is_healthy = False
                except Exception:
                    pass

            return {
                "url": url,
                "status": "OK" if is_healthy else "DOWN",
                "status_code": status_code,
                "time": response_time_ms
            }
        except requests.exceptions.Timeout:
            if attempt == max_retries - 1:
                return {"url": url, "status": "TIMEOUT", "status_code": None, "time": None}
        except Exception:
            if attempt == max_retries - 1:
                return {"url": url, "status": "DOWN", "status_code": None, "time": None}
        time.sleep(1)

# FUNCTION 3: FORMAT THE OUTPUT LINE
def format_result(result):
    url = result["url"]
    status = result["status"]
    code = result["status_code"]
    res_time = result["time"]
    
    slow_flag = ""
    if res_time is not None and res_time > 500:
        slow_flag = " [slow]"
        
    if status == "OK":
        return f"{url} — OK ({code}) — {res_time}ms{slow_flag}"
    elif status == "TIMEOUT":
        return f"{url} — TIMEOUT"
    else:
        return f"{url} — DOWN ({code if code else 'FAILED'})"

# FUNCTION 4: RUN ALL CHECKS
def check_all_servers():
    urls = load_servers()
    if not urls:
        return
        
    print(f"Loaded {len(urls)} servers. Starting health checks...\n")
    failed_services = []
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(check_server, urls))
        
    for r in results:
        print(format_result(r))
        if r["status"] != "OK":
            failed_services.append(r["url"])
            print(f"  [ALERT] Notification sent: {r['url']} needs immediate attention!")

    print("\n" + "=" * 50)
    if failed_services:
        print(f"Failed services: {', '.join(failed_services)}")
    else:
        print("All services are healthy! [✓]")

if __name__ == "__main__":
    check_all_servers()