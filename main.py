from kivy.app import App
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
import os
import subprocess
from natsort import natsorted
from kivy.clock import Clock
from watchdog.observers import Observer
from threading import Thread
import time
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
import random
from functools import partial
from kivy.uix.dropdown import DropDown
from kivy.config import Config
from AnimeCards import *
from AnimeDirectoryHandler import *
from paths import *
import VideoSorter

class MainApp(App):
    def build(self):
        self.root = BoxLayout(orientation="vertical")
        self.title = "AniWatcher"
        self.anime_list = self.first_load()
        self.sort = "A-Z"

        top_layout = BoxLayout(size_hint=(1, 0.1), padding=10)
        add_button = Button(
            text="+",
            size_hint=(None, None),
            size=(50, 50),
            font_size=24,
            background_color=(0.2, 0.8, 0.2, 1),
            color=(1, 1, 1, 1),
        )
        add_button.bind(on_press=lambda x: self.show_add_anime_dialog())
        top_layout.add_widget(add_button)
        self.root.add_widget(top_layout)
        
        random_button = Button(
            text="Random",
            size_hint=(None, None),
            size=(100, 50),
            font_size=18,
            background_color=(0.8, 0.3, 0.3, 1),
            color=(1, 1, 1, 1),
        )
        random_button.bind(on_press=lambda x: self.play_random_series())
        top_layout.add_widget(random_button)

        dropdown = DropDown()
        sort_options = [
            "A-Z", "Z-A", "Least Episodes", "Most Episodes"
        ]
        for option_text in sort_options:
            btn = Button(
                text=option_text,
                size_hint_y=None,
                height=44,
                background_color=(0.3, 0.3, 0.8, 1),
                color=(1, 1, 1, 1),
            )
            btn.bind(on_release=partial(self.handle_selection, option_text, dropdown))
            dropdown.add_widget(btn)

        sort_button = Button(
            text="Sort",
            size_hint=(None, None),
            size=(200, 50),
            font_size=18,
            background_color=(0.3, 0.3, 0.8, 1),
            color=(1, 1, 1, 1),
        )
        sort_button.bind(on_release=lambda btn: dropdown.open(sort_button))
        top_layout.add_widget(sort_button)
        
        self.scroll = ScrollView(size_hint=(1, 0.9))
        self.grid = GridLayout(cols=6, spacing=10, size_hint_y=None, padding=10)
        self.grid.bind(minimum_height=self.grid.setter("height"))

        self.refresh_anime_list()

        self.scroll.add_widget(self.grid)
        self.root.add_widget(self.scroll)

        Thread(target=self.start_directory_monitoring, daemon=True).start()
        Thread(target=VideoSorter.process_files, daemon=True).start()

        return self.root
    
    def start_directory_monitoring(self):
        """Monitor the anime directory for changes (runs in a separate thread)."""
        event_handler = AnimeDirectoryHandler(self.refresh_anime_list)
        observer = Observer()
        observer.schedule(event_handler, ANIME_DIRECTORY_PATH, recursive=False)
        observer.start()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
        observer.join()
    
    def handle_selection(self, option, dropdown, *args):
        """
        Handle the selection of a dropdown option.
        """
        dropdown.dismiss()
        if option == "A-Z":
            self.sort_by_alphabetical()
        elif option == "Z-A":
            self.sort_by_reverse_alphabetical()
        elif option == "Most Episodes":
            self.sort_by_most_episodes()
        elif option == "Least Episodes":
            self.sort_by_least_episodes()

    def display_animes(self):
        """Display animes based on the current list."""
        self.grid.clear_widgets()
        
        
        for anime in self.anime_list:
            card = AnimeCard(anime["name"])
            self.grid.add_widget(card)


    def show_error_popup(self, title, message):
        """Display an error popup."""
        layout = BoxLayout(orientation="vertical", padding=10, spacing=10)
        label = Label(
            text=message,
            halign="center",
            valign="middle",
            size_hint=(1, 0.7),
        )
        layout.add_widget(label)

        close_button = Button(
            text="Close",
            size_hint=(1, 0.3),
            background_color=(0.8, 0.2, 0.2, 1),
            color=(1, 1, 1, 1),
        )
        layout.add_widget(close_button)

        popup = Popup(
            title=title,
            content=layout,
            size_hint=(0.8, 0.4),
        )
        close_button.bind(on_press=popup.dismiss)
        popup.open()
    
    def first_load(self):
        """Initial load of the anime list with episode counts."""
        return natsorted([
            {"name": anime, "episodes": self.count_episodes(anime)}
            for anime in os.listdir(ANIME_DIRECTORY_PATH)
            if os.path.isdir(os.path.join(ANIME_DIRECTORY_PATH, anime))
            and anime != "Archived"
            and self.count_episodes(anime) > 0
        ])

    def refresh_anime_list(self):
        """Refresh the anime list."""
        self.grid.clear_widgets()
        self.anime_list = [
            {"name": anime, "episodes": self.count_episodes(anime)}
            for anime in os.listdir(ANIME_DIRECTORY_PATH)
            if os.path.isdir(os.path.join(ANIME_DIRECTORY_PATH, anime))
            and anime != "Archived"
            and self.count_episodes(anime) > 0
        ]
        if self.sort == "A-Z":
            self.sort_by_alphabetical()
        elif self.sort == "Z-A":
            self.sort_by_reverse_alphabetical()
        elif self.sort == "Most Episodes":
            self.sort_by_most_episodes()
        elif self.sort == "Least Episodes":
            self.sort_by_least_episodes()
        self.display_animes()

    def count_episodes(self, anime_name):
        """Count the number of episodes in an anime folder."""
        anime_path = os.path.join(ANIME_DIRECTORY_PATH, anime_name)
        return len([
            file
            for file in os.listdir(anime_path)
            if file.endswith((".mp4", ".mkv", ".avi"))
        ])

    def show_add_anime_dialog(self):
        """Show a dialog for adding a new anime."""
        layout = BoxLayout(orientation="vertical", padding=10, spacing=10)

        label = Label(
            text="Enter the name of the new anime folder:",
            size_hint=(1, 0.3),
            halign="center",
            valign="middle",
        )
        layout.add_widget(label)

        text_input = TextInput(hint_text="Folder name", multiline=False)
        layout.add_widget(text_input)

        button_box = BoxLayout(size_hint=(1, 0.3), spacing=10)
        cancel_button = Button(text="Cancel", size_hint=(0.5, 1))
        add_button = Button(text="Add", size_hint=(0.5, 1))

        layout.add_widget(button_box)
        button_box.add_widget(cancel_button)
        button_box.add_widget(add_button)

        popup = Popup(
            title="Add New Anime",
            content=layout,
            size_hint=(0.8, 0.4),
        )

        cancel_button.bind(on_press=popup.dismiss)

        def add_anime_folder(instance):
            folder_name = text_input.text.strip()
            if folder_name:
                new_folder_path = os.path.join(ANIME_DIRECTORY_PATH, folder_name)
                if not os.path.exists(new_folder_path):
                    os.makedirs(new_folder_path)
                    Clock.schedule_once(lambda dt: self.refresh_anime_list())
                popup.dismiss()

        add_button.bind(on_press=add_anime_folder)

        popup.open()
    
    def play_random_series(self):
        """Play a random series from the start."""
        if not self.anime_list:
            print("No series available to play.")
            return

        random_anime = random.choice(self.anime_list)
        anime_path = os.path.join(ANIME_DIRECTORY_PATH, random_anime["name"])

        episodes = natsorted(
            [
                os.path.join(anime_path, file)
                for file in os.listdir(anime_path)
                if file.endswith((".mp4", ".mkv", ".avi"))
            ]
        )

        if episodes:
            try:
                subprocess.Popen([VLC_PATH] + episodes)
            except FileNotFoundError:
                print(f"Error: VLC not found at {VLC_PATH}")
            except Exception as e:
                print(f"An error occurred while starting VLC: {e}")
        else:
            print(f"No episodes found in {random_anime}.")
    
    def sort_by_alphabetical(self):
        """Sort anime list alphabetically."""
        self.sort="A-Z"
        self.anime_list = natsorted(self.anime_list, key=lambda x: x["name"])
        self.display_animes()

    def sort_by_reverse_alphabetical(self):
        """Sort anime list in reverse alphabetical order."""
        self.sort="Z-A"
        self.anime_list = natsorted(self.anime_list, key=lambda x: x["name"], reverse=True)
        self.display_animes()

    def sort_by_most_episodes(self):
        """Sort anime list by most episodes."""
        self.sort="Most Episodes"
        self.anime_list = natsorted(self.anime_list, key=lambda x: x["episodes"], reverse=True)
        self.display_animes()

    def sort_by_least_episodes(self):
        """Sort anime list by least episodes."""
        self.sort="Least Episodes"
        self.anime_list = natsorted(self.anime_list, key=lambda x: x["episodes"])
        self.display_animes()


if __name__ == "__main__":
    Config.set('input', 'mouse', 'mouse,multitouch_on_demand')
    MainApp().run()

def get_folders():
    return [
        anime for anime in os.listdir(ANIME_DIRECTORY_PATH) 
        if os.path.isdir(os.path.join(ANIME_DIRECTORY_PATH, anime)) and anime != "Archived"
    ]

"""
BUILD COMMAND:
pyinstaller --onefile --windowed --icon=Anime.ico --name="AniWatcher" --add-data "AnimeCards.py;." --add-data "AnimeDirectoryHandler.py;." --add-data "EpisodeItem.py;." --add-data "paths.py;." --add-data "VideoSorter.py;." main.py
"""