import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import pandas as pd
import urllib.parse
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def run_campaign(driver):
    print("Loading contacts from Excel...")
    # 1. READ THE FILE (The "Who")
    # This looks for 'contacts.xlsx' inside the container folder
    df = pd.read_excel('contacts.xlsx') 
    
    wait = WebDriverWait(driver, 20)

    # 2. LOOP THROUGH EACH ROW
    for index, row in df.iterrows():
        name = row['Name']
        phone = str(row['Phone'])
        discount = row['Discount']
        
        # 3. CONSTRUCT THE MESSAGE (The "What")
        message = f"Hi {name}, here is your voucher for {discount} off!"
        print(f"Processing: {name} ({phone})...")
        
        try:
            # Encode message for URL
            encoded_msg = urllib.parse.quote(message)
            link = f"https://web.whatsapp.com/send?phone={phone}&text={encoded_msg}"
            driver.get(link)
            
            # 4. WAIT FOR SEND BUTTON (The "Selenium" Logic)
            # Note: This selector acts as the 'Trigger'
            send_btn = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label='Send']"))
            )
            send_btn.click()
            
            print(f" -> Sent!")
            time.sleep(5) # Random sleep is good to avoid bans
            
        except Exception as e:
            print(f" -> Failed: {e}")
            
def run_bot():
    print("Connecting to remote browser...")
    
    options = Options()
    # Ensure this path is mounted in your docker-compose.yml for persistence!
    options.add_argument("--user-data-dir=/home/seluser/userdata") 
    
    driver = None
    
    # --- RETRY LOGIC (Keep this as is) ---
    for i in range(30): 
        try:
            driver = webdriver.Remote(
                command_executor='http://selenium:4444/wd/hub',
                options=options
            )
            print("Successfully connected to Selenium Grid!")
            break 
        except Exception as e:
            print(f"Selenium not ready yet (Attempt {i+1}/30). Waiting 1s...")
            time.sleep(1)
            
    if not driver:
        raise Exception("Timed out waiting for Selenium to start.")

    try:
        print("Opening WhatsApp Web...")
        driver.get("https://web.whatsapp.com")

        # --- IMPORTANT: WAIT FOR SCAN ---
        print("Waiting for QR Code scan... (Check http://localhost:7900)")
        
        # This waits up to 60 seconds for the 'chats' pane to appear (indicating login success)
        # If you haven't scanned yet, you need to go to localhost:7900 NOW.
        wait = WebDriverWait(driver, 60)
        try:
            # We wait for the side pane that lists conversations
            wait.until(EC.presence_of_element_located((By.ID, "pane-side")))
            print("Login detected!")
        except:
            print("Login timed out or element not found. Please scan quickly next time.")

        # --- RUN THE CAMPAIGN ---
        run_campaign(driver)

        # Keep browser open for a bit after finishing so you can see results
        time.sleep(10)

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        print("Closing session...")
        driver.quit()

if __name__ == "__main__":
    run_bot()