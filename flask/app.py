from flask import Flask, abort, render_template, request, flash, Response, send_from_directory
import subprocess, os, threading

# Don't forget this little script to make previews of the skins:
# mkdir skins ; for i in  models/skins/* ; do j=`echo $i | sed s/.png// | sed s#models/skins/##`; python dance_robot.py --skin $j; mv png_frames/frame_0001.png skins/$j.png ; done

app = Flask(__name__, static_folder=None)


@app.route('/static/<path:filename>')
def static(filename):
    directory, _, asset = filename.partition('/')
    if directory not in ('previews', 'movies'):
        abort(404)
    return send_from_directory(os.path.join(app.root_path, directory), asset)

# GLOBAL VARIABLE!!!
process = None

def get_filenames(directory, extension):
    full_paths = [os.path.join(directory, filename) for filename in os.listdir(directory) if filename.endswith(extension)]
    sorted_files = sorted(full_paths, key=os.path.getmtime, reverse=True)
    return [os.path.splitext(os.path.basename(filename))[0] for filename in sorted_files]

@app.route('/')
def index():
    music_files = get_filenames('music', '.mp3')
    background_files = get_filenames('backgrounds', '.png')
    skin_files = get_filenames('models/skins', '.png')
    return render_template('index.html', music_files=music_files, background_files=background_files, skin_files=skin_files)

@app.route('/submit', methods=['POST'])
def submit():
    music = request.form.get('selectionBox')
    background = request.form.get('radioGroup1')
    skin = request.form.get('radioGroup2')
    if music == None:
        music = ""
    if background == None:
        background = ""
    if skin == None:
        skin = ""
    

    # Check if a process is already running
    if process is not None and process.poll() is None:
        # Process is still running, don't start a new one
        return """<p align=center> +
      <a href='/'>Make Movies</a> |  +
      <a href='/movies'>See Movies</a> |  +
      <a href="upload">Upload Stuff</a>" +
    "</p> <br> The script is already running. Please Try again later.""", 400
    
    # Start the script in a new thread to avoid blocking
    threading.Thread(target=start_script, args=(music,background,skin)).start()
    return render_template('execute.html')
def start_script(music,background,skin):
    """Function to start the script with arguments."""
    global process
    process = subprocess.Popen(['./script.sh', skin,background,music],
                               stdout=subprocess.PIPE, 
                               stderr=subprocess.STDOUT,
                               text=True)
@app.route('/stream') # called by execute template
def stream():
    """Route to stream the script output."""
    return Response(generate_script_output(), mimetype='text/event-stream')
def generate_script_output():
    global process  # Indicate that we are using the global variable

    if process is not None:
        for line in iter(process.stdout.readline, ''):
            yield f"data: {line}\n\n"
    else:
        yield "data: Not running.\n\n"



@app.route('/movies')
def movies():
    movie_files = get_filenames('movies', '.mp4')
    return render_template('movies.html', movie_files=movie_files)

@app.route('/upload')
def upload():
    return render_template('upload.html')

@app.route('/upload-background', methods=['POST'])
def uploadBackground():
    # check if the post request has the file part
    if 'file' not in request.files:
        flash('No file part')
        return redirect('/upload')
    file = request.files['file']
    # if user does not select file, browser also
    # submit an empty part without filename
    if file.filename == '':
        flash('No selected file')
        return redirect('/upload')
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join('backgrounds/', filename))
        flash('Success')
        return redirect(url_for('index'))

def create_app():
    app = Flask(__name__)
    # Setup, configuration, and route definitions go here (do I have any?)
    return app

def main():
    app = create_app()
    app.run(threaded=True)

if __name__ == '__main__':
    app.run(threaded=True,debug=True)

