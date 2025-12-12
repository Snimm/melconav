import requests
import time
import json
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://localhost:5007"

def test_controls():
    print("--- Testing Chat Controls ---")

    # 1. Test Reset
    print("\n1. Testing Reset...")
    try:
        # Check initial state
        res = requests.get(f"{BASE_URL}/state", verify=False)
        initial_history = res.json().get('chat_history', [])
        print(f"Initial history count: {len(initial_history)}")
        
        # Send a message
        print("Sending 'Test Message 1'...")
        requests.post(f"{BASE_URL}/ask", json={"query": "Test Message 1"}, verify=False)
        
        # Check state
        res = requests.get(f"{BASE_URL}/state", verify=False)
        history_after_msg = res.json().get('chat_history', [])
        print(f"History after msg count: {len(history_after_msg)}")
        
        if len(history_after_msg) <= len(initial_history):
            print("FAIL: Message not added.")
        else:
            print("Message added successfully.")
            
        # Reset
        print("calling /reset_chat...")
        requests.post(f"{BASE_URL}/reset_chat", verify=False)
        
        # Verify
        res = requests.get(f"{BASE_URL}/state", verify=False)
        final_history = res.json().get('chat_history', [])
        print(f"History after reset count: {len(final_history)}")
        
        if len(final_history) == 0:
            print("PASS: Reset cleared history.")
        else:
            print(f"FAIL: History not empty. Content: {final_history}")
            
    except Exception as e:
        print(f"ERROR in Reset Test: {e}")

    # 2. Test Undo
    print("\n2. Testing Undo...")
    try:
        # Send a message
        print("Sending 'Test Message A'...")
        requests.post(f"{BASE_URL}/ask", json={"query": "Test Message A"}, verify=False)
        
        # Verify it's there
        res = requests.get(f"{BASE_URL}/state", verify=False)
        count_before_undo = len(res.json().get('chat_history', []))
        print(f"Count before undo: {count_before_undo}")
        
        # Undo
        print("calling /undo_chat...")
        requests.post(f"{BASE_URL}/undo_chat", verify=False)
        
        # Verify
        res = requests.get(f"{BASE_URL}/state", verify=False)
        count_after_undo = len(res.json().get('chat_history', []))
        print(f"Count after undo: {count_after_undo}")
        
        if count_after_undo < count_before_undo:
             print("PASS: Undo reduced history.")
        else:
             print("FAIL: Undo did not reduce history.")
             
    except Exception as e:
        print(f"ERROR in Undo Test: {e}")

    # 3. Test Stop Endpoint Existence
    print("\n3. Testing Stop Endpoint...")
    try:
        res = requests.post(f"{BASE_URL}/stop", verify=False)

        if res.status_code == 200:
            print("PASS: Stop endpoint returns 200.")
        else:
            print(f"FAIL: Stop endpoint returned {res.status_code}")
    except Exception as e:
        print(f"ERROR in Stop Test: {e}")

if __name__ == "__main__":
    # Wait for server to start if we just restarted it
    time.sleep(2) 
    test_controls()
