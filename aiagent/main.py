import os, sys
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types

from prompts import system_prompt
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

def main():
    # Accept user input from command line
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User Prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    # memory
    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    # available functions
    available_functions =types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    # call the model, handle responses, etc.
    for _ in range(20):

        # Call model
        response = client.models.generate_content(
            model="gemini-3.5-flash", 
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt
            )
        )

        if response is None or response.usage_metadata is None:
            print("No response from LLM!")
            return
        
        # Append model response to conversation history
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)
        
        # Tokens
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        # Handle function calls
        if response.function_calls:
            function_responses = []
            for function_call_part in response.function_calls:
                function_call_result = call_function(function_call_part, args.verbose)
                function_responses.append(function_call_result.parts[0])
            messages.append(types.Content(role="user", parts=function_responses))
        else:
            print(response.text)
            return

    else:
        print("hit max iterations without finishing")
        sys.exit(1)

main()
