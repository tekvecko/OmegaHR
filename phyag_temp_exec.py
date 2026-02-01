#!/usr/bin/env python3
import sys
import json
import socket
import time
import urllib.request
import urllib.error

# Configuration
MOJEID_USERINFO_URL = "https://mojeid.cz/oidc/userinfo/"
TIMEOUT_SECONDS = 30  # Increased timeout
MAX_RETRIES = 3

def get_mojeid_info(access_token):
    """
    Fetches user identity from MojeID OIDC endpoint with retries and extended timeout.
    """
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
        "User-Agent": "PhyAg-Termux-Agent/1.1"
    }

    req = urllib.request.Request(MOJEID_USERINFO_URL, headers=headers)

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"Connecting to API (Attempt {attempt}/{MAX_RETRIES})...")
            
            with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
                if response.status == 200:
                    raw_data = response.read().decode('utf-8')
                    return json.loads(raw_data)
                else:
                    print(f"API Error: Server returned status {response.status}")
                    return None

        except urllib.error.HTTPError as e:
            print(f"HTTP Error: {e.code} - {e.reason}")
            if e.code == 401:
                print("Hint: Access Token is invalid or expired.")
                return None
            # Do not retry on client errors (4xx)
            if 400 <= e.code < 500:
                return None
        except (socket.timeout, urllib.error.URLError) as e:
            # Handle timeouts and connection errors
            print(f"Connection Error: {e}")
            if attempt < MAX_RETRIES:
                print(f"Waiting 2 seconds before retry...")
                time.sleep(2)
            else:
                print("Max retries exceeded. Check your internet connection.")
        except Exception as e:
            print(f"Unexpected Error: {e}")
            return None
    
    return None

def parse_address(data):
    """
    Parses OIDC address claim.
    """
    address = data.get('address')
    
    print("\n>>> LOCATION DATA <<<")
    if not address:
        print("Attribute 'address' not found in identity data.")
        return

    if isinstance(address, dict):
        formatted = address.get('formatted')
        if formatted:
            print(f"Full Address: {formatted}")
        
        street = address.get('street_address')
        city = address.get('locality')
        postal = address.get('postal_code')
        country = address.get('country')

        if street: print(f"Street: {street}")
        if city:   print(f"City:   {city}")
        if postal: print(f"ZIP:    {postal}")
        if country:print(f"Region: {country}")
    else:
        print(f"Address raw data: {address}")

def main():
    print("--- PhyAg MojeID Identity Fetcher (Robust) ---")
    
    if len(sys.argv) > 1:
        token = sys.argv[1]
    else:
        print("Enter valid OAuth2 Access Token for MojeID:")
        try:
            token = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            sys.exit(0)

    if not token:
        print("Error: No token provided.")
        sys.exit(1)

    user_data = get_mojeid_info(token)

    if user_data:
        print("\n>>> IDENTITY CONFIRMED <<<")
        print(f"Sub (ID): {user_data.get('sub')}")
        print(f"Name:     {user_data.get('name')}")
        print(f"Email:    {user_data.get('email')}")
        
        parse_address(user_data)
    else:
        print("\nFailed to retrieve identity.")
        sys.exit(1)

if __name__ == "__main__":
    main()