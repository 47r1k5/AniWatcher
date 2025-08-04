from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from send2trash import send2trash
import os
import subprocess
from natsort import natsorted
from paths import *



class EpisodeItem(BoxLayout):
    """Widget for a single episode with play and remove functionality."""

    def __init__(self, anime_card, episode_name, episode_path, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "horizontal"
        self.size_hint_y = None
        self.height = 40
        self.episode_path = episode_path
        self.anime_card = anime_card

        episode_label = Label(
            text=episode_name,
            size_hint=(0.7, 1),
            halign="left",
            valign="middle",
            font_size=18,
            color=(1, 1, 1, 1),
        )
        episode_label.bind(size=episode_label.setter("text_size"))
        self.add_widget(episode_label)

        play_button = Button(
            text="Play",
            size_hint=(0.15, 1),
            font_size=18,
            background_color=(0.3, 0.3, 0.3, 1),
            color=(1, 1, 1, 1),
        )
        play_button.bind(on_press=lambda x: self.play_episode())
        self.add_widget(play_button)

        remove_button = Button(
            text="Remove",
            size_hint=(0.15, 1),
            font_size=18,
            background_color=(0.8, 0.2, 0.2, 1),
            color=(1, 1, 1, 1),
        )
        remove_button.bind(on_press=lambda x: self.remove_episode())
        self.add_widget(remove_button)

    def play_episode(self):
        """Play the selected episode and all subsequent episodes in the folder."""
        try:
            anime_folder = os.path.dirname(self.episode_path)

            all_episodes = natsorted(
                [
                    os.path.join(anime_folder, file)
                    for file in os.listdir(anime_folder)
                    if file.endswith((".mp4", ".mkv", ".avi"))
                ]
            )

            start_index = all_episodes.index(self.episode_path)

            playlist = all_episodes[start_index:]
            subprocess.Popen([VLC_PATH] + playlist)
        except FileNotFoundError:
            print(f"Error: VLC not found at {VLC_PATH}")
        except Exception as e:
            print(f"An error occurred while starting VLC: {e}")

    def remove_episode(self):
        """Remove the selected episode by sending it to the Recycle Bin."""
        send2trash(self.episode_path)
        self.parent.remove_widget(self)
        self.anime_card.refresh_counter()
