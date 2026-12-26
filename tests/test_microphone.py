from voice_engine import listen_to_voice, speak_text

speak_text("Hi, I'm Deepu. Please tell me your question.")

question = listen_to_voice()

if question:
    print("Recognized question:", question)
    speak_text("I understood your question.")
else:
    speak_text("Sorry, please try again.")