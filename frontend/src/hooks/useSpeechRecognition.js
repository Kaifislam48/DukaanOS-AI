import { useEffect, useRef, useState } from "react";

export function useSpeechRecognition() {
  const recognition = useRef(null);
  const [listening, setListening] = useState(false);
  const [error, setError] = useState("");

  const Recognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

  const supported = Boolean(Recognition);

  function stop() {
    recognition.current?.stop();
  }

  function start(onResult, language = "hi-IN") {
    if (!Recognition) {
      setError("Speech recognition is unavailable in this browser.");
      return;
    }

    if (recognition.current) return;

    window.speechSynthesis?.cancel();
    setError("");

    const instance = new Recognition();

    instance.lang = language;
    instance.continuous = false;
    instance.interimResults = false;
    instance.maxAlternatives = 1;

    instance.onstart = () => setListening(true);

    instance.onresult = (event) => {
      const transcript =
        event.results[0][0].transcript.trim();

      if (transcript) onResult(transcript);
    };

    instance.onerror = (event) => {
      setError(`Microphone: ${event.error}`);
    };

    instance.onend = () => {
      recognition.current = null;
      setListening(false);
    };

    recognition.current = instance;

    try {
      instance.start();
    } catch {
      recognition.current = null;
      setListening(false);
      setError("Could not start microphone.");
    }
  }

  useEffect(() => {
    return () => recognition.current?.abort();
  }, []);

  return { start, stop, listening, supported, error };
}
