export function speak(message, language = "hi-IN") {
  if (!window.speechSynthesis) return;

  window.speechSynthesis.cancel();

  const utterance = new SpeechSynthesisUtterance(message);

  utterance.lang = language;
  utterance.rate = 0.95;

  const voices = window.speechSynthesis.getVoices();

  const voice = voices.find(
    (item) => item.lang === language
  );

  if (voice) utterance.voice = voice;

  window.speechSynthesis.speak(utterance);
}
