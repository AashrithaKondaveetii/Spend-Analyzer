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


if __name__ == '__main__':
    app.run(debug=True, port=5000)
