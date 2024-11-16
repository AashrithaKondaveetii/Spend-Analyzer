class Model:
    """Abstract base model class for song app"""

    def save(self, *args):
        """Save a  new entry to the data model."""
        pass

    def view(self):
        """Retrieve all entries from the data model."""
        pass

    def delete(self, song_id):
        """Delete an entry by ID from the data model."""
        pass

    def update(self, song_id, *args):
        """Update an entry in the data model."""
        pass
