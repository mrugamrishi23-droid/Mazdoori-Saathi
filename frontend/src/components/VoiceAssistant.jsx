
import { Mic, MicOff, Volume2 } from "lucide-react";

const languageCodes = {
  English: "en-IN",
  Telugu: "te-IN",
  Hindi: "hi-IN",
};

export function speak(text, language) {
  if (!("speechSynthesis" in window)) return;

  window.speechSynthesis.cancel();

  const message = new SpeechSynthesisUtterance(text);
  message.lang = languageCodes[language] || "en-IN";
  message.rate = 0.9;

  window.speechSynthesis.speak(message);
}

export default function VoiceAssistant({
  language,
  onTranscript,
  listening,
  setListening,
}) {
  function startListening() {
    const SpeechRecognition =
      window.SpeechRecognition ||
      window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      alert(
        "Voice recognition is unavailable. Please use Chrome or Edge, or type your message."
      );
      return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = languageCodes[language] || "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 3;

    recognition.onstart = () => setListening(true);

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      onTranscript(transcript);
    };

    recognition.onerror = (event) => {
      setListening(false);
      console.error("Speech error:", event.error);
      alert("We couldn't understand clearly. Please try again or type.");
    };

    recognition.onend = () => setListening(false);

    recognition.start();
  }

  return (
    <div className="voice-panel">
      <div className="voice-heading">
        <Volume2 size={22} />
        <span>Talk to Mazdoori Saathi</span>
      </div>

      <button
        className={`mic-button ${listening ? "listening" : ""}`}
        onClick={startListening}
        aria-label="Start voice recording"
      >
        {listening ? <MicOff size={36} /> : <Mic size={36} />}
      </button>

      <p>
        {listening
          ? "Listening... Speak naturally"
          : "Tap the microphone and speak"}
      </p>

      <small>
        Telugu · Hindi · English
      </small>
    </div>
  );
}
