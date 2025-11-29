import datetime

class MediaItem:
    def __init__(self, title, src, storage_type="local", item_id=None, added=None):
        self.id = item_id if item_id else datetime.datetime.now().timestamp()
        self.title = title
        self.src = src
        self.storage_type = storage_type
        self.added = added if added else datetime.datetime.now().strftime("%d.%m.%Y")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "src": self.src,
            "storage_type": self.storage_type,
            "added": self.added
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data.get("title"),
            src=data.get("src"),
            storage_type=data.get("storage_type", "local"),
            item_id=data.get("id"),
            added=data.get("added")
        )