import sys
import urllib3
import youtube_search_python

print("--- Diagnostic Information ---")
try:
    print(f"Python Executable: {sys.executable}")
    print(f"youtube-search-python version: {youtube_search_python.__version__}")
    print(f"urllib3 version: {urllib3.__version__}")
except Exception as e:
    print(f"An error occurred: {e}")
print("----------------------------")