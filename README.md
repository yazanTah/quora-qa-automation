# Quora QA Automation

An automation tool built with Python, Selenium, and the DeepSeek API to automatically find and answer questions on Quora. It reads from your Quora answering queue, utilizes the DeepSeek chat completion model to generate thorough, human-like answers, and posts them.

## Key Features

- **Isolated Chrome Profile**: Spawns a dedicated Chrome profile (`chrome_profile/`) inside the project folder. This stores session cookies locally, allowing you to log in once manually and remain authenticated across restarts.
- **DeepSeek Integration**: Uses the official `openai` Python SDK configured with DeepSeek's endpoints to write context-aware, well-structured answers.
- **Robust UI Locators**: Employs fallback locator strategies (XPaths and CSS selectors) to interact with Quora's dynamic layouts.
- **Polite Execution**: Implements safe session limits (default 5 posts per run) and randomized cooldown intervals (15 to 30 seconds) to emulate human browsing behavior.
- **Interactive Configuration**: Helper setup script to securely configure and verify your API keys locally.

---

## Prerequisites

- **Python 3.8+**
- **Google Chrome** (Selenium handles the webdriver installation automatically on run)
- **DeepSeek API Key** (Get one at [DeepSeek Platform](https://platform.deepseek.com/))

---

## Installation & Setup

1. **Clone the Repository** (or download the files locally):
   ```bash
   git clone <your-repository-url>
   cd quora-qa-automation
   ```

2. **Install Dependencies**:
   Install the required Python modules using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the API Key**:
   Run the interactive setup helper to configure your DeepSeek API key:
   ```bash
   python set_deepseek_api_key.py
   ```
   This will prompt you for your key and save it securely in a local `.env` file. (Alternatively, you can manually create a `.env` file with `DEEPSEEK_API_KEY=your_key_here`).

---

## How to Use

1. **Start the Automation Bot**:
   ```bash
   python quora_automation.py
   ```

2. **First Run Setup (Authentication)**:
   - On the very first run, Chrome will launch.
   - You will have **15 seconds** to manually log in to Quora (using Google, Facebook, or your credentials) if you aren't already.
   - Once logged in, Selenium stores your active session in the local `chrome_profile/` folder. You will not need to log in again on future runs.

3. **Automation Cycle**:
   - The bot navigates to `https://www.quora.com/answer`.
   - It extracts the first available question from the queue.
   - It sends the question to DeepSeek to generate a detailed response.
   - It inputs and posts the answer on Quora.
   - It waits a randomized delay (15-30s) before fetching the next question to avoid spam triggers.
   - By default, it stops after posting **5 answers**.

---

## Technical Architecture & Customization

### Local Configuration
All API variables are loaded using `python-dotenv`. Make sure `.env` is never committed to remote repositories. The `.gitignore` included in this repository handles this automatically.

### File Structure
- `quora_automation.py`: Main script containing Selenium bot logic and DeepSeek completions.
- `set_deepseek_api_key.py`: CLI script to manage the local `.env` file.
- `requirements.txt`: Python package dependencies.
- `.gitignore`: Configured to exclude `.env`, python compiled files (`__pycache__`), and local browser profiles (`chrome_profile`).

### Adjusting Limits
To change the maximum number of posts per session, modify the `max_answers` variable inside the `main()` function of [quora_automation.py](file:///z:/yazandownload/CODE/quora-qa-automation-main/quora_automation.py):
```python
max_answers = 5  # Modify this to adjust how many answers to post per run
```

---

## Disclaimer

This project is for educational and personal use only. Use it responsibly and in accordance with Quora's Terms of Service regarding bot usage and automated content generation. Overuse of automated posting can lead to account restriction or suspension.
