import sqlite3
from datetime import date
from .Model import Model

DB_FILE = 'songs.db'

class model(Model):
    def __init__(self):
        """Initialize the database and create the table if it doesn't exist."""
        connection = sqlite3.connect(DB_FILE)
        cursor = connection.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS songs (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            title TEXT,
                            genre TEXT,
                            performer TEXT,
                            writer TEXT,
                            release_date TEXT,
                            lyrics TEXT,
                            rating INTEGER,
                            url TEXT)''')
        cursor.close()

    def save(self, title, genre, performer, writer, release_date, lyrics, rating, url):
        """Save a new song to the database."""
        connection = sqlite3.connect(DB_FILE)
        cursor = connection.cursor()
        params = (title, genre, performer, writer, release_date, lyrics, rating, url)
        cursor.execute("INSERT INTO songs (title, genre, performer, writer, release_date, lyrics, rating, url) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", params)
        connection.commit()
        cursor.close()

    def view(self):
        """View all songs in the database."""
        connection = sqlite3.connect(DB_FILE)
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM songs")
        songs = cursor.fetchall()
        cursor.close()
        return songs

    def delete(self, song_id):
        """Delete a song from the database by ID."""
        connection = sqlite3.connect(DB_FILE)
        cursor = connection.cursor()
        cursor.execute("DELETE FROM songs WHERE id=?", (song_id,))
        connection.commit()
        cursor.close()

    def update(self, song_id, title, genre, performer, writer, release_date, lyrics, rating, url):
        """Update a song entry."""
        connection = sqlite3.connect(DB_FILE)
        cursor = connection.cursor()
        params = (title, genre, performer, writer, release_date, lyrics, rating, url, song_id)
        cursor.execute("""UPDATE songs
                          SET title=?, genre=?, performer=?, writer=?, release_date=?,
                              lyrics=?, rating=?, url=?
                          WHERE id=?""", params)
        connection.commit()
        cursor.close()

    def view_by_id(self, song_id):
        """Retrieve a specific song by ID."""
        connection = sqlite3.connect(DB_FILE)
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM songs WHERE id=?", (song_id,))
        song = cursor.fetchone()
        cursor.close()
        return song


