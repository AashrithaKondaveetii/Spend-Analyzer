from google.cloud import datastore

class SongModel:
    def __init__(self):
        """Initialize a Datastore client"""
        self.client = datastore.Client()

    def save(self, title, genre, performer, writer, release_date, lyrics, rating, url):
        """Create a new song entry in Datastore"""
        key = self.client.key("Song")  # Use "Song" as the kind to avoid conflict
        entity = datastore.Entity(key=key)
        entity.update({
            "title": title,
            "genre": genre,
            "performer": performer,
            "writer": writer,
            "release_date": release_date,
            "lyrics": lyrics,
            "rating": rating,
            "url": url
        })
        self.client.put(entity)

    def view(self):
       """Retrieve all song entries"""
       query = self.client.query(kind="Song")
       songs = []
       for entity in query.fetch():
           song = dict(entity)  # Convert the entity to a dictionary
           song['id'] = entity.key.id  # Add the unique ID to each song dictionary
           songs.append(song)
       return songs


    def delete(self, song_id):
        """Delete a song entry by ID"""
        key = self.client.key("Song", song_id)
        self.client.delete(key)

    def update(self, song_id, title, genre, performer, writer, release_date, lyrics, rating, url):
        """Update an existing song entry"""
        key = self.client.key("Song", song_id)
        entity = self.client.get(key)
        if entity:
            entity.update({
                "title": title,
                "genre": genre,
                "performer": performer,
                "writer": writer,
                "release_date": release_date,
                "lyrics": lyrics,
                "rating": rating,
                "url": url
            })
            self.client.put(entity)

    def view_by_id(self, song_id):
        """Retrieve a specific song by ID"""
        key = self.client.key("Song", song_id)
        return self.client.get(key)
