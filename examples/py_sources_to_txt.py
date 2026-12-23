# Read multiple Python files and combine them into a single text file
with open("showcase_app-codebase.txt", "w", encoding="utf-8") as output_file:
    for filename in ["showcase_pyqt_app.py",
                     "showcase_sources.py",
                     "showcase_ui.py",
                     "ta_charts.py",
                     "stylesheet.py",
                     "settings.json",
                     ]:  # List your Python files here
        with open(filename, "r", encoding="utf-8") as input_file:
            content = input_file.read()
            output_file.write(f"--- Start of {filename} ---\n")
            output_file.write(content)
            output_file.write(f"\n--- End of {filename} ---\n\n")
