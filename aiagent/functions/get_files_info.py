import os
from google.genai import types

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_directory = os.path.normpath(os.path.join(abs_working_dir, directory))

        # Title for directories
        if directory == ".":
            print("Result for current directory:")
        else:
            print(f"Result for '{directory}' directory:")

        # Check if 'target_directory' is actual inside the 'abs_working_directory'
        valid_target_dir = os.path.commonpath([abs_working_dir, target_directory]) == abs_working_dir
        if not valid_target_dir:
            return f'   Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        # Check if 'directory' arg given is an actual directory
        if not os.path.isdir(target_directory):
            return f'   Error: "{directory}" is not a directory'
        
        # Return 'directory' contents
        final_response = ""
        contents = os.listdir(target_directory)
        for content in contents: 
            content_path = os.path.join(target_directory, content)
            is_dir = os.path.isdir(content_path)
            size = os.path.getsize(content_path)
            final_response += f"    - {content}: file_size={size} bytes, is_dir={is_dir}\n"

        return final_response
    
    except Exception as e:
        return f"   Error: While getting file info {e}"


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)