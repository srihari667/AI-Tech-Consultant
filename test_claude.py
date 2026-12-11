
import os
from dotenv import load_dotenv
from anthropic import Anthropic

# Load API key from the .env file
load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")

if not api_key:
    print("ERROR: API key not found in .env file.")
else:
    try:
        client = Anthropic(api_key=api_key)

        response = client.messages.create(
            model="claude-3-5-haiku-20241022",
            max_tokens=100,
            messages=[
                {
                    "role": "user",
                    "content": "Say hello and confirm you are connected."
                }
            ]
        )

        print("Claude API connection successful!")
        print(response.content[0].text)

    except Exception as error:
        print("Claude API connection failed.")
        print("Error:", error)