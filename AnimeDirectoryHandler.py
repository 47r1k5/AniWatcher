from paths import *
from kivy.clock import Clock
from watchdog.events import FileSystemEventHandler


class AnimeDirectoryHandler(FileSystemEventHandler):
    def __init__(self, refresh_callback):
        super().__init__()
        self.refresh_callback = refresh_callback

    def on_moved(self, event):
        """Refresh the list when a file or folder is moved."""
        Clock.schedule_once(lambda dt: self.refresh_callback())

    def on_modified(self, event):
        """Refresh the list when a file or folder is modified."""
        Clock.schedule_once(lambda dt: self.refresh_callback())

    def on_created(self, event):
        """Refresh the list when a new anime is added."""
        Clock.schedule_once(lambda dt: self.refresh_callback())

    def on_deleted(self, event):
        """Refresh the list when an anime is removed."""
        Clock.schedule_once(lambda dt: self.refresh_callback())
