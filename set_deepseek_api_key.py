# Description: This script checks and configures the DeepSeek API key in a local .env file.
# Usage: python set_deepseek_api_key.py

import os
from dotenv import load_dotenv, set_key

# Define path to local .env file in the current directory
dotenv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')

def check_deepseek_api_key():
    """
    Checks if DEEPSEEK_API_KEY is set in environment or local .env.
    Returns the key if found, else None.
    """
    # Load .env file if it exists
    if os.path.exists(dotenv_path):
        load_dotenv(dotenv_path, override=True)
    
    api_key = os.environ.get('DEEPSEEK_API_KEY')
    if api_key:
        # Validate minimal format length (simple check)
        if len(api_key.strip()) > 5:
            return api_key.strip()
    return None

def prompt_and_save_api_key():
    """
    Prompts the user to enter their DeepSeek API key and writes it to .env.
    """
    print("\n=== DeepSeek API Key Configuration ===")
    print("This key will be saved locally to a '.env' file in this directory.")
    print("You can get a key from: https://platform.deepseek.com/\n")
    
    api_key = input("Enter your DeepSeek API key: ").strip()
    if not api_key:
        print("Error: API Key cannot be empty.")
        return None
    
    # Write to local .env file
    try:
        # Create empty file if it doesn't exist
        if not os.path.exists(dotenv_path):
            with open(dotenv_path, 'w') as f:
                pass
        
        set_key(dotenv_path, 'DEEPSEEK_API_KEY', api_key)
        print(f"SUCCESS: Saved API key to: {dotenv_path}")
        # Reload environment
        load_dotenv(dotenv_path, override=True)
        return api_key
    except Exception as e:
        print(f"Error saving API key to file: {e}")
        return None

if __name__ == '__main__':
    key = check_deepseek_api_key()
    if key:
        print("SUCCESS: DeepSeek API key is already configured.")
    else:
        print("DeepSeek API key is not set.")
        prompt_and_save_api_key()
