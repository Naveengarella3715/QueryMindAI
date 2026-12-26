import pyttsx3
import sounddevice as sd
import speech_recognition as sr


# =================================
# TEXT TO SPEECH
# =================================

def speak_text(text):

    engine = pyttsx3.init()

    engine.setProperty(
        "voice",
        r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech\Voices\Tokens\TTS_MS_EN-US_ZIRA_11.0"
    )

    engine.setProperty("rate", 165)
    engine.setProperty("volume", 1.0)

    engine.say(text)
    engine.runAndWait()
    engine.stop()


# =================================
# SPEECH TO TEXT
# =================================

def listen_to_voice():

    sample_rate = 16000
    duration = 5

    recognizer = sr.Recognizer()

    print("Listening... Speak now!")

    recording = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16"
    )

    sd.wait()

    audio_data = sr.AudioData(
        recording.tobytes(),
        sample_rate,
        2
    )

    try:
        print("Recognizing your voice...")

        question = recognizer.recognize_google(audio_data)

        print("You said:", question)

        return question

    except sr.UnknownValueError:
        print("Sorry, I could not understand your voice.")
        return None

    except sr.RequestError as error:
        print("Speech recognition error:", error)
        return None