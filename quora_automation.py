# Description: This script automates the process of answering questions on Quora using DeepSeek AI.
# Usage: python quora_automation.py

import os
import sys
import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from openai import OpenAI

# Import the local API key module
import set_deepseek_api_key

class QuoraBot:
    def __init__(self, api_key):
        self.api_key = api_key
        # Initialize the OpenAI compatible client for DeepSeek
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.deepseek.com/v1"  # DeepSeek API endpoint
        )
        self.driver = None

    def setup_driver(self):
        """
        Sets up the Chrome driver with a localized profile inside the workspace.
        This avoids using the user's personal profile and prevents the need to kill Chrome.
        """
        print("Setting up Chrome driver...")
        options = Options()
        options.add_experimental_option("excludeSwitches", ["enable-logging"])
        
        # Define a local user data directory inside the current folder
        project_dir = os.path.dirname(os.path.abspath(__file__))
        profile_dir = os.path.join(project_dir, "chrome_profile")
        options.add_argument(f"--user-data-dir={profile_dir}")
        options.add_argument("profile-directory=Default")
        
        # Add typical arguments to prevent automation detection and speed up load times
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-extensions")
        options.add_argument("--start-maximized")
        
        # In Selenium 4, ChromeDriverManager is built-in and downloads automatically
        self.driver = webdriver.Chrome(options=options)
        self.driver.implicitly_wait(10)
        self.driver.set_page_load_timeout(60)
        print("Chrome driver setup completed successfully.")

    def open_answer_page(self):
        """
        Navigates to the Quora answer queue page.
        """
        print("Navigating to https://www.quora.com/answer ...")
        self.driver.get("https://www.quora.com/answer")
        time.sleep(3)

    def extract_question(self):
        """
        Extracts the first question listed on the page.
        Tries multiple locator strategies for robustness.
        """
        print("Locating a question on the page...")
        
        # Define fallback selectors for Quora's layout
        xpath_selectors = [
            # Link containing question path
            '//a[contains(@href, "/unanswered/") or contains(@href, "/q/")]//span',
            # Old nested selector fallback
            '//*[@id="mainContent"]/div/div/div[1]/div/div[2]/div[1]/div/div/div/div/div/div/div/div[1]/div[1]/span/span/a/div/div/div/div/span/span',
            # Bold headers which usually indicate questions
            '//div[contains(@class, "qu-fontWeight--bold")]//span',
            # Direct question links
            '//a[contains(@class, "question_link")]//span'
        ]
        
        for xpath in xpath_selectors:
            try:
                element = self.driver.find_element(By.XPATH, xpath)
                question_text = element.text.strip()
                if question_text and len(question_text) > 5:
                    print(f"Found Question: \"{question_text}\"")
                    return question_text
            except NoSuchElementException:
                continue
            except Exception as e:
                print(f"Selector exception: {e}")
                continue
                
        print("Warning: Could not locate a question using current XPaths.")
        return ""

    def generate_answer(self, question):
        """
        Calls DeepSeek API to write an answer for the given question.
        """
        if not question:
            print("No question provided to generate an answer.")
            return None
            
        print("Requesting answer from DeepSeek (model: deepseek-chat)...")
        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {
                        "role": "system", 
                        "content": (
                            "You are a helpful, articulate, and knowledgeable writer on Quora. "
                            "Write a comprehensive, engaging, and well-structured answer. "
                            "Use clean paragraphs and bullet points if they improve readability. "
                            "Sound natural, informative, and avoid standard AI templates."
                        )
                    },
                    {"role": "user", "content": question}
                ],
                temperature=0.7,
                max_tokens=800
            )
            
            if not response.choices:
                raise ValueError("DeepSeek returned an empty response.")
                
            answer = response.choices[0].message.content.strip()
            print("\nGenerated Answer Preview:")
            print("-" * 40)
            print(answer[:200] + ("..." if len(answer) > 200 else ""))
            print("-" * 40)
            return answer
        except Exception as e:
            print(f"Error generating answer from DeepSeek: {e}")
            return None

    def post_answer(self, answer):
        """
        Automates clicking the answer button, pasting the answer, and submitting it.
        """
        if not answer:
            print("Cannot post an empty answer.")
            return False

        print("Locating the 'Answer' button...")
        answer_buttons = [
            '//button[.//div[text()="Answer"]]',
            '//button[contains(., "Answer")]',
            '//span[text()="Answer"]/ancestor::button',
            '#mainContent div button'
        ]
        
        clicked = False
        for xpath in answer_buttons:
            try:
                if xpath.startswith('/'):
                    button = self.driver.find_element(By.XPATH, xpath)
                else:
                    button = self.driver.find_element(By.CSS_SELECTOR, xpath)
                
                # Make sure it's clickable
                WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(button))
                button.click()
                clicked = True
                print("Clicked 'Answer' button.")
                break
            except Exception:
                continue

        if not clicked:
            print("Error: Could not locate or click the 'Answer' button.")
            return False

        time.sleep(3) # Wait for text box modal to open

        print("Locating answer text area...")
        editor_selectors = [
            '//div[@contenteditable="true"]',
            '//div[@role="textbox"]',
            'div.doc.section'
        ]
        
        pasted = False
        for xpath in editor_selectors:
            try:
                if xpath.startswith('/'):
                    text_area = self.driver.find_element(By.XPATH, xpath)
                else:
                    text_area = self.driver.find_element(By.CSS_SELECTOR, xpath)
                
                text_area.click()
                # Use send_keys. For very long answers, we might want to split or type it.
                text_area.send_keys(answer)
                pasted = True
                print("Successfully pasted the answer.")
                break
            except Exception as e:
                print(f"Failed pasting via selector: {xpath}. Error: {e}")
                continue

        if not pasted:
            print("Error: Could not locate text area to paste answer.")
            return False

        # Wait a moment for UI to register typing
        time.sleep(random.uniform(3.0, 5.0))

        print("Locating and clicking 'Post' button...")
        post_buttons = [
            '//button[.//div[text()="Post"]]',
            '//button[contains(., "Post")]',
            '//span[text()="Post"]/ancestor::button'
        ]
        
        posted = False
        for xpath in post_buttons:
            try:
                post_btn = self.driver.find_element(By.XPATH, xpath)
                WebDriverWait(self.driver, 5).until(EC.element_to_be_clickable(post_btn))
                post_btn.click()
                posted = True
                print("Clicked 'Post' button successfully.")
                break
            except Exception:
                continue

        if not posted:
            print("Warning: Could not submit the answer. Please check if there is an open dialog or credential popup.")
            return False

        # Sleep to allow submission request to complete
        time.sleep(5)

        # Try to dismiss credential dialog if it appears
        try:
            credential_options = [
                '//span[contains(text(), "credential")]',
                '//button[contains(., "Use")]'
            ]
            for xpath in credential_options:
                try:
                    elem = self.driver.find_element(By.XPATH, xpath)
                    elem.click()
                    print("Handled credential selection popup.")
                    time.sleep(2)
                    break
                except NoSuchElementException:
                    continue
        except Exception:
            pass

        return True

    def close(self):
        if self.driver:
            self.driver.quit()
            print("Browser closed.")

def main():
    # 1. Verify DeepSeek API Key setup
    api_key = set_deepseek_api_key.check_deepseek_api_key()
    if not api_key:
        print("DeepSeek API Key is not set.")
        api_key = set_deepseek_api_key.prompt_and_save_api_key()
        if not api_key:
            print("Cannot run the automation without an API key. Exiting.")
            sys.exit(1)

    print("Initializing Quora QA bot...")
    bot = QuoraBot(api_key)
    
    try:
        bot.setup_driver()
        
        # We loop to answer questions
        loop_count = 0
        max_answers = 5  # Safe default limit per session to avoid spam blocks
        
        while loop_count < max_answers:
            print(f"\n--- Processing Cycle {loop_count + 1}/{max_answers} ---")
            bot.open_answer_page()
            
            # Allow user time to log in manually during the first run if necessary
            if loop_count == 0:
                print("NOTE: If this is your first run, please ensure you are logged into Quora in the Chrome window.")
                print("Waiting 15 seconds to allow page loading/login check...")
                time.sleep(15)
                
            question = bot.extract_question()
            if not question:
                print("No question found on page. Refreshing page after a short wait...")
                time.sleep(10)
                continue
                
            # Ask DeepSeek to write an answer
            answer = bot.generate_answer(question)
            if not answer:
                print("Skipping posting because answer generation failed.")
                time.sleep(5)
                continue
                
            # Submit the answer on Quora
            success = bot.post_answer(answer)
            if success:
                print("Successfully answered the question!")
                loop_count += 1
            else:
                print("Failed to post the answer. Retrying next question...")
            
            # Politeness delay to avoid detection
            delay = random.uniform(15.0, 30.0)
            print(f"Waiting {delay:.1f} seconds before the next cycle...")
            time.sleep(delay)
            
        print("\nTarget number of answers posted. Bot is shutting down gracefully.")
        
    except KeyboardInterrupt:
        print("\nBot interrupted by user. Shutting down...")
    except Exception as e:
        print(f"\nAn error occurred during bot operation: {e}")
    finally:
        bot.close()

if __name__ == '__main__':
    main()
