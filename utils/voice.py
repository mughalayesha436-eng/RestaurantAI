
import io
import speech_recognition as sr


def transcribe_audio(audio_bytes):
    """
    Convert microphone audio into English text.
    """

    if not audio_bytes:
        return ""

    recognizer = sr.Recognizer()

    try:
        audio_file = sr.AudioFile(io.BytesIO(audio_bytes))

        with audio_file as source:
            audio = recognizer.record(source)

        text = recognizer.recognize_google(
            audio,
            language="en-US"
        )

        return text

    except sr.UnknownValueError:
        return "Sorry, I could not understand your speech."

    except sr.RequestError as error:
        return f"Speech recognition service error: {error}"

    except Exception as error:
        return f"Voice input error: {error}"
