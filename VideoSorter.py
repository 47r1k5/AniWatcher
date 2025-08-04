from paths import *
from google import genai
import time
import os
import shutil

from main import get_folders

VIDEO_EXTENSIONS = [".mkv", ".mp4", ".avi", ".mov", ".flv"]


def get_video_files():
    """Retrieve all video files in the temp folder."""
    return [
        f
        for f in os.listdir(TEMP_FOLDER_PATH)
        if f.lower().endswith(tuple(VIDEO_EXTENSIONS))
    ]


def is_file_locked(file_path):
    """Check if the file is locked using os.rename()."""
    try:
        temp_path = file_path + ".tmp"
        os.rename(file_path, temp_path)
        os.rename(temp_path, file_path)
        return False
    except OSError:
        return True


def sort_file(file_path, folder_list):
    """Uses Google Gemini AI to determine the correct folder and renames/moves the file."""
    file_name = os.path.basename(file_path)

    client = genai.Client(api_key=API_KEY)
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=f"I have a file named {file_name} and I have folders named: {folder_list}. " +
        f"Give me back only the name of the folder it should go and the episode number " +
        f"(just the number) in the following format: Folder name;Episode number. " +
        f"If there is no folder to put it, give back: None. " +
        f"For example, this is an anime video file's name: [Reaktor] Fullmetal Alchemist Brotherhood - E01.mkv " +
        f"and there is a 'Hagane no Renkinjutsushi' folder, then your answer is: Hagane no Renkinjutsushi;1",
    )

    result = response.text.strip()
    print(f"Response: {result}")

    if result != "None":
        folder, episode_number = result.split(";")
        new_title = (
            f"{folder} - E{episode_number.zfill(4)}{os.path.splitext(file_name)[1]}"
        )
        old_path = file_path
        new_path = os.path.join(ANIME_DIRECTORY_PATH, folder, new_title)

        while True:
            try:
                os.rename(old_path, os.path.join(TEMP_FOLDER_PATH, new_title))
                shutil.move(os.path.join(TEMP_FOLDER_PATH, new_title), new_path)
                print(f"{new_title} was moved to {folder}")
                break
            except PermissionError:
                print(f"File is still locked. Retrying in 5s...")
                time.sleep(5)


def process_files():
    """Continuously check for new files and process them."""
    print(f"Starting folder monitoring in {TEMP_FOLDER_PATH}...")
    while True:
        video_files = get_video_files()

        if not video_files:
            print("No files to process. Waiting 5 seconds before rescanning...")
            time.sleep(5)
            continue

        print(f"Found {len(video_files)} video files. Checking each one...")

        for video in video_files:
            file_path = os.path.join(TEMP_FOLDER_PATH, video)

            if is_file_locked(file_path):
                print(f"{video} is still in use. Skipping...")
                continue

            print(f"Processing: {video}")
            sort_file(file_path, get_folders())

        print("Rescanning the folder in 5 seconds...")
        time.sleep(5)
