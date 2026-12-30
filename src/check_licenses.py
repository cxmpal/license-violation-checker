import json
import sys
import urllib.request

# List of licenses that are NOT allowed in our MIT project
FORBIDDEN_LICENSES = ["GPL", "AGPL"]


def get_package_name(line):
    # Remove spaces and line breaks at the beginning and end
    line = line.strip()

    # If the line includes a version (e.g., requests==2.31.0), keep only the name
    separators = ["==", ">=", "<=", "~=", "!=", ">", "<"]
    for sep in separators:
        if sep in line:
            parts = line.split(sep)
            return parts[0].strip()

    return line


def get_license_from_pypi(package_name):
    url = "https://pypi.org/pypi/" + package_name + "/json"

    try:
        # Open the PyPI web page and read the data in JSON format
        response = urllib.request.urlopen(url)
        text = response.read().decode("utf-8")
        data = json.loads(text)

        info = data["info"]
        license_text = ""

        # PyPI sometimes stores the license in 'license_expression', other times in 'license'
        if info.get("license_expression") is not None:
            license_text = license_text + " " + str(info.get("license_expression"))

        if info.get("license") is not None:
            license_text = license_text + " " + str(info.get("license"))

        # Also join the 'classifiers' tags because sometimes the license is only listed there
        classifiers = info.get("classifiers", [])
        for tag in classifiers:
            license_text = license_text + " " + tag

        return license_text.upper()

    except Exception as error:
        print("Error checking package " + package_name + ": " + str(error))
        return "UNKNOWN"


def is_forbidden_license(license_text):
    # Remove 'LGPL' from the text so it is not confused with 'GPL' (LGPL is usually compatible)
    clean_text = license_text.replace("LGPL", "")

    for forbidden in FORBIDDEN_LICENSES:
        if forbidden in clean_text:
            return True

    return False


def main():
    print("Analyzing licenses in requirements.txt...\n")
    violations = []

    # 1. Open the file and read all lines
    file = open("requirements.txt", "r", encoding="utf-8")
    lines = file.readlines()
    file.close()

    # 2. Loop through each line one by one
    for line in lines:
        clean_line = line.strip()

        # Skip empty lines or comments starting with #
        if clean_line == "" or clean_line.startswith("#"):
            continue

        name = get_package_name(clean_line)
        license_info = get_license_from_pypi(name)

        # 3. Check if there is a conflict
        if is_forbidden_license(license_info):
            print("[ERROR] CONFLICT: " + name + " has an incompatible license.")
            violations.append(name)
        else:
            print("[OK] " + name + " is compatible.")

    # 4. Final result for GitHub Actions
    if len(violations) > 0:
        print("\nLicense violations found in:", violations)
        sys.exit(1)  # 1 tells GitHub that the check FAILED (red cross)
    else:
        print("\nAll licenses are compatible.")
        sys.exit(0)  # 0 tells GitHub that everything PASSED (green checkmark)


# Start the program
main()