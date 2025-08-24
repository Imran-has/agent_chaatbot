import os  # For accessing environment variables
import chainlit as cl  # type: ignore # Web UI framework for chat applications
import google.generativeai as genai  # type: ignore # Google's Generative AI library
from dotenv import load_dotenv  # type: ignore # For loading environment variables
from agent_chaatbot. my_agents import computer  

# Load environment variables from .env file
load_dotenv()

# Get Gemini API key from environment variables
gemini_api_key = os.getenv("GEMINI_API_KEY")

# Configure Gemini with API key
genai.configure(api_key=gemini_api_key)

# Initialize Gemini model
model = genai.GenerativeModel(
    model_name="gemini-2.0-flash"  # Using Gemini's flash model for faster responses
)

# Handler for when a new chat session starts
@cl.on_chat_start
async def handle_chat_start():
    cl.user_session.set("history", [])  # Initialize empty chat history

    await cl.Message(
        content="Hello! How can I help you today?"
    ).send()  # Send welcome message

# Handler for incoming chat messages
@cl.on_message
async def handle_message(message: cl.Message):
    history = cl.user_session.get("history")  # Get chat history from session

    history.append(
        {"role": "user", "content": message.content}
    )  # Add user message to history

    # Math related message check
    if "math" in message.content.lower():
        response_text = computer(message.content)
    else:
        # Format chat history for Gemini model
        formatted_history = []
        for msg in history:
            role = "user" if msg["role"] == "user" else "model"  # Determine message role
            formatted_history.append(
                {"role": role, "parts": [{"text": msg["content"]}]}
            )  # Format message

        response = model.generate_content(formatted_history)  # Get response from Gemini

        response_text = (
            response.text if hasattr(response, "text") else ""
        )  # Extract response text safely

    history.append(
        {"role": "assistant", "content": response_text}
    )  # Add assistant response to history
    cl.user_session.set("history", history)  # Update session history

    await cl.Message(content=response_text).send()  # Send response to user