from dotenv import load_dotenv

from fortyguard import FortyGuardClient


load_dotenv()

print("Connecting to FortyGuard...")

client = FortyGuardClient()

print("API key detected.")
print("Base URL:", client.base_url)

try:
    response = client.fetch_api_key_usage()

    print("\nSuccessfully connected to FortyGuard!")
    print("Usage response:")
    print(response)

except Exception as e:
    print("\nFortyGuard connection failed.")
    print(type(e).__name__)
    print(e)