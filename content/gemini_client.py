import google.generativeai as genai
import os
from dotenv import load_dotenv
import time
import google.api_core.exceptions

class GeminiAPIClient:
    def __init__(self):
        load_dotenv()
        self._api_key = os.getenv("GEMINI_API_KEY")
        self._api_ready = False
        self._error_message = ""
        try:
            if not self._api_key:
                raise ValueError("GEMINI_API_KEY not found.")
            genai.configure(api_key=self._api_key)
            self._api_ready = True
        except Exception as e:
            self._error_message = str(e)
            print(f"API Client Init Error: {self._error_message}")

    def is_ready(self):
        return self._api_ready

    def get_error_message(self):
        return self._error_message

    def generate_content(self, prompt_text, model_name="gemini-1.5-flash", max_retries=5, initial_delay=1):
        if not self.is_ready():
            raise Exception("API not ready.")

        retries = 0
        current_delay = initial_delay

        while retries < max_retries:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt_text)
                if response.candidates and response.text is not None:
                    return response.text
                return "No content generated."
            except google.api_core.exceptions.ResourceExhausted as e:
                retries += 1
                print(f"Rate limit hit. Retrying in {current_delay} seconds... (Attempt {retries}/{max_retries})")
                time.sleep(current_delay)
                current_delay *= 2
                if current_delay > 60:
                    current_delay = 60
            except Exception as e:
                return f"API Call Error: {e}"
        
        return f"API Call Error: Max retries ({max_retries}) exhausted due to rate limiting."

if __name__ == "__main__":
    client = GeminiAPIClient()
    if client.is_ready():
        print("Gemini API client is ready.")
        try:
            response = client.generate_content("What is the capital of Canada?")
            print(f"Response: {response}")
        except Exception as e:
            print(f"Error generating content: {e}")
    else:
        print(f"Gemini API client not ready: {client.get_error_message()}")
