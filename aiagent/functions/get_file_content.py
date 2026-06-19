import os
from config import MAX_CHARS
from google.genai import types

def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))

        # Check if in same path
        verified_path = os.path.commonpath([abs_working_dir, abs_file_path]) == abs_working_dir
        if not verified_path:
           return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        # Check if file path contains a file
        if not os.path.isfile(abs_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        # Output file content
        file_content_string = ""
        with open(abs_file_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if len(file_content_string) >= MAX_CHARS:
                file_content_string += (
                    f'[...File "{file_path}"] truncated at {MAX_CHARS} characters'
                )
        
        return file_content_string

    except Exception as e:
        return f"Error: When fetching file content; {e}"


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the full contents of a file within the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
        },
    ),
)