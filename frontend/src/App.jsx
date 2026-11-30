import { useEffect, useRef, useState } from "react";
import {
  Store, Mic, MicOff, Send, Bot, ShieldCheck,
  Wallet, Users, Receipt, Plus, Volume2,
  VolumeX, RefreshCw, Check, X, LoaderCircle,
  AlertCircle, ArrowUpRight, ArrowDownLeft,
} from "lucide-react";

import { api } from "./services/api";
import { speak } from "./services/speech";
import { currency } from "./utils/currency";
import { useSpeechRecognition } from "./hooks/useSpeechRecognition";
import "./App.css";

function App() {
  const [sessionId] = useState(() => crypto.randomUUID());
  const [customers, setCustomers] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [balances, setBalances] = useState({});
  const [connected, setConnected] = useState(false);

  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Namaste! Main aapka digital khata assistant hoon. Udhaar, repayment ya balance ke baare mein batayein.",
    },
  ]);

  const [pending, setPending] = useState(null);
  const [input, setInput] = useState("");
  const [customerName, setCustomerName] = useState("");
  const [language, setLanguage] = useState("hi-IN");
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [busy, setBusy] = useState(false);
  const [addingCustomer, setAddingCustomer] = useState(false);
  const [error, setError] = useState("");

  const requestLock = useRef(false);
  const chatEnd = useRef(null);
  const refreshVersion = useRef(0);

  const speech = useSpeechRecognition();

  async function refreshLedger() {
    const version = ++refreshVersion.current;

    try {
      const [people, entries] = await Promise.all([
        api.getCustomers(),
        api.getTransactions(),
      ]);

      const results = await Promise.all(
        people.map((person) => api.getBalance(person.id))
      );

      if (version !== refreshVersion.current) return;

      setCustomers(people);
      setTransactions(entries);

      setBalances(
        Object.fromEntries(
          results.map((item) => [
            item.customer_id,
            Number(item.outstanding_balance),
          ])
        )
      );

      setConnected(true);
    } catch (err) {
      if (version !== refreshVersion.current) return;
      setConnected(false);
      setError(err.message);
    }
  }

  useEffect(() => {
    refreshLedger();
  }, []);

  useEffect(() => {
    chatEnd.current?.scrollIntoView({
      behavior: "smooth",
      block: "nearest",
    });
  }, [messages, busy]);

  async function sendMessage(value) {
    const text = value.trim();

    if (!text || requestLock.current) return;

    requestLock.current = true;
    setBusy(true);
    setError("");
    setInput("");

    setMessages((previous) => [
      ...previous,
      { role: "user", text },
    ]);

    try {
      const response = await api.sendMessage(sessionId, text);

      setPending(response.pending || null);

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: response.message,
          status: response.status,
        },
      ]);

      if (voiceEnabled) {
        speak(response.message, language);
      }

      if (response.status === "completed") {
        await refreshLedger();
      }
    } catch (err) {
      setError(err.message);
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: "Request failed. Please check your connection and ledger before retrying.",
        },
      ]);
    } finally {
      requestLock.current = false;
      setBusy(false);
    }
  }

  async function addCustomer(event) {
    event.preventDefault();

    const name = customerName.trim();

    if (!name || addingCustomer) return;

    setAddingCustomer(true);
    setError("");

    try {
      await api.createCustomer(name);
      setCustomerName("");
      await refreshLedger();
    } catch (err) {
      setError(err.message);
    } finally {
      setAddingCustomer(false);
    }
  }

  function toggleMicrophone() {
    if (busy) return;

    if (speech.listening) {
      speech.stop();
      return;
    }

    speech.start(sendMessage, language);
  }

  function toggleVoice() {
    if (voiceEnabled) window.speechSynthesis?.cancel();
    setVoiceEnabled(!voiceEnabled);
  }

  const totalOutstanding = Object.values(balances).reduce(
    (sum, amount) => sum + amount,
    0
  );

  const customerMap = Object.fromEntries(
    customers.map((customer) => [customer.id, customer.name])
  );

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <div className="brand-icon"><Store size={26} /></div>
          <div>
            <h1>DukaanOS <span>AI</span></h1>
            <p>Digital Khata for Bharat</p>
          </div>
        </div>

        <div className={`connection ${connected ? "online" : "offline"}`}>
          <span className="connection-dot" />
          {connected ? "Connected" : "Disconnected"}
        </div>
      </header>

      <main className="container">
        <section className="intro">
          <div>
            <p className="eyebrow">YOUR BUSINESS, YOUR VOICE</p>
            <h2>Namaste, Dukandaar!</h2>
            <p>Manage your daily udhaar without typing.</p>
          </div>

          <button
            className="secondary-button"
            onClick={refreshLedger}
            aria-label="Refresh ledger"
          >
            <RefreshCw size={17} /> Refresh
          </button>
        </section>

        <section className="stats">
          <Stat
            icon={<Wallet />}
            label="Outstanding balance"
            value={currency(totalOutstanding)}
          />
          <Stat
            icon={<Users />}
            label="Customers"
            value={customers.length}
          />
          <Stat
            icon={<Receipt />}
            label="Recent transactions"
            value={transactions.length}
          />
        </section>

        {(error || speech.error) && (
          <div className="error-banner" role="alert">
            <AlertCircle size={20} />
            <span>{error || speech.error}</span>
            <button
              onClick={() => setError("")}
              aria-label="Dismiss error"
            >
              <X size={18} />
            </button>
          </div>
        )}

        <div className="workspace">
          <section className="panel assistant">
            <div className="panel-header">
              <div className="panel-title">
                <Bot size={23} />
                <div>
                  <h3>Voice Assistant</h3>
                  <p>Speak naturally. We handle the khata.</p>
                </div>
              </div>

              <div className="voice-settings">
                <select
                  aria-label="Speech language"
                  value={language}
                  disabled={speech.listening || busy}
                  onChange={(event) => setLanguage(event.target.value)}
                >
                  <option value="hi-IN">Hindi</option>
                  <option value="en-IN">English</option>
                </select>

                <button
                  className="icon-button"
                  onClick={toggleVoice}
                  aria-label={voiceEnabled ? "Mute voice" : "Enable voice"}
                >
                  {voiceEnabled ? <Volume2 /> : <VolumeX />}
                </button>
              </div>
            </div>

            <div className="chat" aria-live="polite">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`message-row ${message.role}`}
                >
                  {message.role === "assistant" && (
                    <div className="bot-avatar"><Bot size={19} /></div>
                  )}

                  <div className="bubble">
                    {message.status === "completed" && (
                      <div className="completed-label">
                        <Check size={15} /> Completed
                      </div>
                    )}
                    {message.text}
                  </div>
                </div>
              ))}

              {busy && (
                <div className="processing">
                  <LoaderCircle className="spin" size={19} />
                  Processing your instruction...
                </div>
              )}

              <div ref={chatEnd} />
            </div>

            {pending && (
              <div className="pending">
                <div className="pending-label">
                  Awaiting confirmation - not saved
                </div>

                <div className="pending-details">
                  <div>
                    <strong>{pending.customer_name}</strong>
                    <p>{pending.kind === "credit" ? "Credit / Udhaar" : "Repayment"}</p>
                  </div>

                  <strong className="pending-amount">
                    {currency(pending.amount)}
                  </strong>
                </div>

                <div className="pending-actions">
                  <button
                    className="primary-button"
                    disabled={busy || speech.listening}
                    onClick={() => sendMessage("Haan kar do")}
                  >
                    <Check size={18} /> Confirm
                  </button>

                  <button
                    className="secondary-button"
                    disabled={busy || speech.listening}
                    onClick={() => sendMessage("Cancel karo")}
                  >
                    <X size={18} /> Cancel
                  </button>
                </div>

                <small>Say a new amount to correct this transaction.</small>
              </div>
            )}

            <div className="voice-area">
              <button
                className={`mic-button ${speech.listening ? "listening" : ""}`}
                disabled={busy || !speech.supported}
                onClick={toggleMicrophone}
                aria-label={speech.listening ? "Stop listening" : "Start microphone"}
              >
                {speech.listening ? <MicOff size={34} /> : <Mic size={34} />}
              </button>

              <strong>
                {busy
                  ? "Processing..."
                  : speech.listening
                    ? "Listening..."
                    : "Tap to speak"}
              </strong>

              <p>
                {speech.supported
                  ? "Hindi, Hinglish or English"
                  : "Microphone unsupported. Use text input."}
              </p>
            </div>

            <form
              className="message-form"
              onSubmit={(event) => {
                event.preventDefault();
                sendMessage(input);
              }}
            >
              <input
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="Type your instruction..."
                maxLength={1000}
                aria-label="Your instruction"
                disabled={busy || speech.listening}
              />

              <button
                type="submit"
                className="primary-button"
                disabled={busy || speech.listening || !input.trim()}
                aria-label="Send instruction"
              >
                <Send size={20} />
              </button>
            </form>

            <div className="security-note">
              <ShieldCheck size={16} />
              Financial transactions require explicit confirmation.
            </div>
          </section>

          <aside className="sidebar">
            <section className="panel">
              <div className="panel-title">
                <Users size={22} />
                <div>
                  <h3>Customers</h3>
                  <p>Manage your digital khata</p>
                </div>
              </div>

              <form className="customer-form" onSubmit={addCustomer}>
                <input
                  value={customerName}
                  onChange={(event) => setCustomerName(event.target.value)}
                  placeholder="Customer name"
                  aria-label="Customer name"
                  maxLength={120}
                />

                <button
                  className="primary-button"
                  disabled={addingCustomer || !customerName.trim()}
                  aria-label="Add customer"
                >
                  <Plus size={20} />
                </button>
              </form>

              <div className="customer-list">
                {customers.length === 0 && (
                  <p className="empty">Add your first customer.</p>
                )}

                {customers.map((customer) => (
                  <div className="customer-row" key={customer.id}>
                    <div className="avatar">
                      {customer.name.charAt(0).toUpperCase()}
                    </div>
                    <div className="customer-info">
                      <strong>{customer.name}</strong>
                      <small>Outstanding</small>
                    </div>
                    <strong>{currency(balances[customer.id])}</strong>
                  </div>
                ))}
              </div>
            </section>

            <section className="panel">
              <div className="panel-title">
                <Receipt size={22} />
                <div>
                  <h3>Recent Transactions</h3>
                  <p>Recorded financial activity</p>
                </div>
              </div>

              <div className="transaction-list">
                {transactions.length === 0 && (
                  <p className="empty">No transactions recorded.</p>
                )}

                {transactions.slice(0, 10).map((transaction) => (
                  <div className="transaction-row" key={transaction.id}>
                    <div className={`transaction-icon ${transaction.kind}`}>
                      {transaction.kind === "credit"
                        ? <ArrowUpRight size={20} />
                        : <ArrowDownLeft size={20} />}
                    </div>

                    <div className="customer-info">
                      <strong>
                        {customerMap[transaction.customer_id] || "Customer"}
                      </strong>
                      <small>
                        {transaction.kind === "credit" ? "Udhaar" : "Repayment"}
                        {" - "}
                        {new Date(transaction.created_at).toLocaleDateString("en-IN")}
                      </small>
                    </div>

                    <strong>
                      {transaction.kind === "credit" ? "+" : "-"}
                      {currency(transaction.amount)}
                    </strong>
                  </div>
                ))}
              </div>
            </section>
          </aside>
        </div>

        <footer>
          DukaanOS AI - Built for Bharat
          <span>Local AI powered by Qwen2.5</span>
        </footer>
      </main>
    </div>
  );
}

function Stat({ icon, label, value }) {
  return (
    <div className="stat">
      <div className="stat-icon">{icon}</div>
      <div>
        <p>{label}</p>
        <strong>{value}</strong>
      </div>
    </div>
  );
}

export default App;
