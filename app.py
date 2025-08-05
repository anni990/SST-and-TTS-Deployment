from flask import Flask, request, render_template, make_response, jsonify
import os
import uuid
from gtts import gTTS
import speech_recognition as sr
from pydub import AudioSegment
import io

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def home():
    return render_template('index.html')

# TEXT TO SPEECH API
@app.route("/text-to-speech", methods=["POST"])
def text_to_speech():
    try:
        text = request.form.get("tts_text")

        if not text:
            return "No text provided", 400

        tts = gTTS(text)
        audio_data = io.BytesIO()
        tts.write_to_fp(audio_data)
        audio_data.seek(0)

        response = make_response(audio_data.read())
        response.headers.set("Content-Type", "audio/mpeg")
        response.headers.set("Content-Disposition", "inline", filename="speech.mp3")
        return response
    except Exception as e:
        print("TTS Error:", e)
        return "Internal server error", 500

@app.route('/speech-to-text', methods=['POST'])
def speech_to_text():
    try:
        audio_file = None

        if 'stt_audio' in request.files:
            audio_file = request.files['stt_audio']
        elif 'live_audio' in request.files:
            audio_file = request.files['live_audio']
        else:
            return "No audio file provided", 400

        raw_filename = f"input_{uuid.uuid4().hex}"
        input_path = os.path.join(UPLOAD_FOLDER, raw_filename + ".webm")
        wav_path = os.path.join(UPLOAD_FOLDER, raw_filename + ".wav")
        audio_file.save(input_path)

        audio = AudioSegment.from_file(input_path)
        audio.export(wav_path, format="wav")

        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)

        return jsonify({'transcription': text})

    except Exception as e:
        return f"STT Error: {str(e)}", 500

if __name__ == '__main__':
    app.run(debug=True)
