from flask import Flask, render_template, request, redirect, url_for
from gbmodel import get_model

app = Flask(__name__)
model = get_model()

@app.route('/')
def index():
    """Buttons to add new song and display them """
    return render_template('index.html')

@app.route('/add', methods=['GET', 'POST'])
def add_song():
    """Add a new song entry via form"""
    if request.method == 'POST':
        title = request.form['title']
        genre = request.form['genre']
        performer = request.form['performer']
        writer = request.form['writer']
        release_date = request.form['release_date']
        lyrics = request.form['lyrics']
        rating = request.form['rating']
        url = request.form['url']
        model.save(title, genre, performer, writer, release_date, lyrics, rating, url)
        return redirect(url_for('index'))
    return render_template('add_song.html')

@app.route('/songs')
def view_songs():
    """View all songs with edit and delete options."""
    songs = model.view()
    return render_template('songs_list.html', songs=songs)

@app.route('/edit/<string:song_id>', methods=['GET', 'POST'])
def edit_song(song_id):
    """Edit an existing song entry"""
    song = model.view_by_id(song_id)
    if request.method == 'POST':
        title = request.form['title']
        genre = request.form['genre']
        performer = request.form['performer']
        writer = request.form['writer']
        release_date = request.form['release_date']
        lyrics = request.form['lyrics']
        rating = request.form['rating']
        url = request.form['url']
        model.update(song_id, title, genre, performer, writer, release_date, lyrics, rating, url)
        return redirect(url_for('index'))
    return render_template('edit_song.html', song=song)

@app.route('/delete/<int:song_id>')
def delete_song(song_id):
    """Delete a song entry"""
    model.delete(song_id)
    return redirect(url_for('view_songs'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
