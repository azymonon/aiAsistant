import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.run_python_file import run_python_file
from functions.write_file import write_file


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

if len(sys.argv) <= 1:
    print('No prompt providec')
    sys.exit(1)

messages = [
    types.Content(role="user", parts=[types.Part(text=sys.argv[1])]),
]

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Display the data of provided file, returns error if none provided, can't access files outside of the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file to display the data of, relative to the working directory.",
            ),
        },
        required=["file_path"]
    ),
)
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute python files in current directory. Additional argument's aren't required. Don't ask for argument's if you aren't given them",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The python file to be executed, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="The array consisting of all additional arguments",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="A list of additional arguments. THE ARGUMENTS AREN'T mandatory, you can run the function without them.",
                ),
            ),
        },
        required=["file_path"]
    ),
)
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write a file in the current directory. You always overwritte whole file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file that you want to edit.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The data that you want to write"
            ),
        },
        required=["file_path"]
    ),
)

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file
    ]
)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

Always start by listing the direcotry and reading the suspected files.
Don't give simple solutions, try to dig deeper and find if there are any issues.

You can give the user an answer only when your certain of it. Don't return thinking parts.
Don't return text if you don't have the answer.
Only return text if you have the finall answer.
If user asks to fix the code, only return the text after you fix it.

Search or read from the working directory if you need to find context to fulfill user's request.

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

dictionary = {
    "get_files_info": get_files_info,
    "write_file": write_file,
    "get_file_content": get_file_content,
    "run_python_file": run_python_file

}

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    if function_call_part.name in dictionary:
        result = dictionary[function_call_part.name]('./calculator', **function_call_part.args)
    else:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": result},
            )
        ],
    )


        

config=types.GenerateContentConfig(
    tools=[available_functions], system_instruction=system_prompt
)


for i in range(30):
    try:
        generated_content = client.models.generate_content(
                                model="gemini-2.0-flash-001",
                                contents=messages,
                                config=config,
                            )   
        
        if generated_content.text:
            print(generated_content.text)
            break

        verbose = False
        if "--verbose" in sys.argv:
            verbose = True
            print(f"User prompt: {sys.argv[1]}\nPrompt tokens: {generated_content.usage_metadata.prompt_token_count}\nResponse tokens: {generated_content.usage_metadata.candidates_token_count}\n")

        for candidate in generated_content.candidates:
            messages.append(candidate.content)

        for function in generated_content.function_calls:
            result = call_function(function, verbose=verbose)

            messages.append(types.Content(
                    role="user",
                    parts=[
                        types.Part.from_function_response(
                            name=str(function),
                            response=result.parts[0].function_response.response,
                        )
                    ],
                )
            )

        if verbose:
            print(f"-> {result.parts[0].function_response.response}")
    except Exception as err:
        print(f"Error: {err}")





