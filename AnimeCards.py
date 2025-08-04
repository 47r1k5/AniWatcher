from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.modalview import ModalView
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.popup import Popup
import os
import subprocess
from natsort import natsorted
from paths import *
from EpisodeItem import *

class AnimeCard(BoxLayout):
    """Custom widget for each anime card."""

    def __init__(self, anime_name, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.size_hint_y = None
        self.height = 450 
        self.width = 90 
        self.padding = 5
        self.spacing = 5
        self.anime_name = anime_name

        with self.canvas.before:
            Color(0.15, 0.15, 0.15, 1)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[10])
        self.bind(size=self._update_rect, pos=self._update_rect)

        self.counter_box = BoxLayout(
            size_hint=(None, None),
            size=(40, 40),
            pos_hint={"x": 0, "y": 1},
        )
        with self.counter_box.canvas.before:
            Color(0.8, 0.2, 0.2, 1)
            RoundedRectangle(size=self.counter_box.size, pos=self.counter_box.pos, radius=[20])
        self.counter_box.bind(size=self._update_counter_bg, pos=self._update_counter_bg)

        self.num_episodes = self.count_episodes()
        self.counter_label = Label(
            text=str(self.num_episodes),
            font_size=18,
            halign="center",
            valign="middle",
            color=(1, 1, 1, 1),
        )
        self.counter_label.bind(size=self.counter_label.setter("text_size"))
        self.counter_box.add_widget(self.counter_label)

        self.add_widget(self.counter_box)

        title_label = Label(
            text=anime_name,
            size_hint=(1, 0.4),
            halign="center",
            valign="middle",
            font_size=28,
            color=(1, 1, 1, 1),
        )
        title_label.bind(size=title_label.setter("text_size"))
        self.add_widget(title_label)
        self.bind(on_touch_down=self.on_card_click)

    def _update_rect(self, *args):
        """Update the card's background when resized or moved."""
        self.rect.size = self.size
        self.rect.pos = self.pos

    def _update_counter_bg(self, instance, value):
        """Update the red rounded box's position."""
        for instruction in instance.canvas.before.children:
            if isinstance(instruction, RoundedRectangle):
                instruction.size = instance.size
                instruction.pos = instance.pos

    def count_episodes(self):
        """Count the number of episodes in the anime folder."""
        anime_path = os.path.join(ANIME_DIRECTORY_PATH, self.anime_name)
        return len([
            file
            for file in os.listdir(anime_path)
            if file.endswith((".mp4", ".mkv", ".avi"))
        ])

    def refresh_counter(self):
        """Refresh the episode counter after an episode is removed."""
        self.num_episodes = self.count_episodes()
        self.counter_label.text = str(self.num_episodes)

    def play_anime(self):
        """Play all episodes in the anime directory."""
        anime_path = os.path.join(ANIME_DIRECTORY_PATH, self.anime_name)
        video_files = [
            os.path.join(anime_path, file)
            for file in os.listdir(anime_path)
            if file.endswith((".mp4", ".mkv", ".avi"))
        ]
        if video_files:
            subprocess.Popen([VLC_PATH] + video_files)

    def show_episodes(self):
        """Display episodes for the selected anime."""
        episodes = self.get_episodes()
        modal = ModalView(size_hint=(0.8, 0.8))
        episode_list = GridLayout(cols=1, spacing=10, size_hint_y=None, padding=10)
        episode_list.bind(minimum_height=episode_list.setter("height"))

        for episode in episodes:
            episode_path = os.path.join(ANIME_DIRECTORY_PATH, self.anime_name, episode)
            episode_item = EpisodeItem(self, episode, episode_path)
            episode_list.add_widget(episode_item)

        scroll_view = ScrollView()
        scroll_view.add_widget(episode_list)
        modal.add_widget(scroll_view)
        modal.open()

    def get_episodes(self):
        """List all episodes in the anime directory."""
        anime_path = os.path.join(ANIME_DIRECTORY_PATH, self.anime_name)
        return natsorted([
            file
            for file in os.listdir(anime_path)
            if file.endswith((".mp4", ".mkv", ".avi"))
        ])

    def on_card_click(self, instance, touch):
        """Handle clicking or right-clicking on the card."""
        if self.collide_point(*touch.pos):
            if touch.button == "left":
                self.play_anime()
            elif touch.button == "right":
                self.show_episodes()
            elif touch.button == "middle":
                self.confirm_delete()

    def confirm_delete(self):
        """Show a popup to confirm deletion of the anime."""
        popup = Popup(
            title="Delete Confirmation",
            size_hint=(0.5, 0.3),
            auto_dismiss=False
        )

        layout = BoxLayout(orientation="vertical", padding=10, spacing=10)

        label = Label(
            text=f"Do you want to delete {self.anime_name}?",
            halign="center",
            valign="middle"
        )
        label.bind(size=label.setter("text_size"))

        button_layout = BoxLayout(size_hint_y=0.3, spacing=10)

        yes_button = Button(text="Yes", background_color=(0.8, 0.2, 0.2, 1))
        no_button = Button(text="No", background_color=(0.2, 0.8, 0.2, 1))

        yes_button.bind(on_release=lambda x: self.delete_anime(popup))
        no_button.bind(on_release=popup.dismiss)

        button_layout.add_widget(yes_button)
        button_layout.add_widget(no_button)

        layout.add_widget(label)
        layout.add_widget(button_layout)

        popup.content = layout
        popup.open()

    def delete_anime(self, popup):
        """Delete the anime by moving it to the trash."""
        from send2trash import send2trash

        anime_path = os.path.join(ANIME_DIRECTORY_PATH, self.anime_name)
        send2trash(anime_path)
        popup.dismiss()