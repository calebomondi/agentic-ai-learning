from functions.get_files_info import get_files_info

def main():
    working_directory = "calculator"

    root_contents = get_files_info(working_directory, ".")
    print(root_contents)
    pkg_content = get_files_info(working_directory, "pkg")
    print(pkg_content)
    pkg_content = get_files_info(working_directory, "/bin")
    print(pkg_content)
    pkg_content = get_files_info(working_directory, "../")
    print(pkg_content)
    pkg_content = get_files_info(working_directory, "main.py")
    print(pkg_content)

main()