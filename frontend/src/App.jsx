import { useState, useRef, useEffect } from "react";
import "./App.css";

import {
  getWebInstrumentations,
  initializeFaro
} from "@grafana/faro-web-sdk";

import { TracingInstrumentation } from "@grafana/faro-web-tracing";
import { ReplayInstrumentation } from "@grafana/faro-instrumentation-replay";

initializeFaro({
  url: "https://faro-collector-url",

  app: {
    name: "Ollama_AI_Assistant",
    version: "1.0.0",
    environment: "production"
  },

  instrumentations: [
    ...getWebInstrumentations(),

    new TracingInstrumentation(),

    new ReplayInstrumentation({
      maskAllInputs: false,
      maskInputOptions: {
        password: true,
        email: true
      },
      maskTextSelector: ".grafana-mask",
      blockSelector: '.grafana-block, input[type="hidden"]',
      ignoreSelector: ".grafana-ignore"
    })
  ]
});

const API_URL = "http://backend-server-ip:8000";

function App() {
  const [model, setModel] = useState("qwen2.5:3b");
  const [messages, setMessages] = useState([]);
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Generate a unique ID for each conversation
  const createConversationId = () => {
    if (
      typeof crypto !== "undefined" &&
      crypto.randomUUID
    ) {
      return crypto.randomUUID();
    }

    return `conv-${Date.now()}-${Math.random().toString(36).slice(2)}`;
  };

  // Maintain the same ID throughout one conversation
  const conversationIdRef = useRef(createConversationId());

  const controllerRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Automatically scroll to the latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "auto",
      block: "end"
    });
  }, [messages, loading]);

  // Stop ongoing generation
  const stopGeneration = () => {
    controllerRef.current?.abort();
  };

  // Send prompt and receive streamed response
  const sendMessage = async (event) => {
    event.preventDefault();

    if (!prompt.trim() || loading) return;

    const userMessage = {
      role: "user",
      content: prompt.trim()
    };

    const updatedMessages = [...messages, userMessage];

    setMessages([
      ...updatedMessages,
      {
        role: "assistant",
        content: ""
      }
    ]);

    setPrompt("");
    setLoading(true);
    setError("");

    const controller = new AbortController();
    controllerRef.current = controller;

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify({
          model,
          conversation_id: conversationIdRef.current,
          messages: updatedMessages
        }),

        signal: controller.signal
      });

      if (!response.ok) {
        throw new Error(
          `Backend returned HTTP ${response.status}`
        );
      }

      if (!response.body) {
        throw new Error(
          "Streaming response is not supported."
        );
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      let buffer = "";

      // Update the current assistant message
      const appendToken = (token) => {
        setMessages((previous) => {
          const updated = [...previous];
          const lastIndex = updated.length - 1;

          if (updated[lastIndex]?.role === "assistant") {
            updated[lastIndex] = {
              ...updated[lastIndex],
              content: updated[lastIndex].content + token
            };
          }

          return updated;
        });
      };

      // Process each NDJSON event
      const processLine = (line) => {
        if (!line.trim()) return;

        const event = JSON.parse(line);

        if (event.type === "token") {
          appendToken(event.content);
        }

        if (event.type === "error") {
          throw new Error(event.content);
        }
      };

      while (true) {
        const { value, done } = await reader.read();

        if (done) break;

        buffer += decoder.decode(value, {
          stream: true
        });

        const lines = buffer.split("\n");

        buffer = lines.pop() || "";

        for (const line of lines) {
          processLine(line);
        }
      }

      // Process any remaining buffered data
      buffer += decoder.decode();

      if (buffer.trim()) {
        processLine(buffer);
      }

    } catch (err) {
      if (err.name !== "AbortError") {
        setError(err.message);
      }
    } finally {
      if (controllerRef.current === controller) {
        controllerRef.current = null;
      }

      setLoading(false);
    }
  };

  // Start a fresh conversation
  const clearChat = () => {
    if (loading) return;

    conversationIdRef.current = createConversationId();

    setMessages([]);
    setError("");
  };

  return (
    <div className="app-container">

      <aside className="sidebar">

        <div className="brand">
          <span className="brand-icon">✦</span>
          <h2>GenAI Lab</h2>
        </div>

        <button
          className="new-chat"
          onClick={clearChat}
          disabled={loading}
        >
          + New conversation
        </button>

        <div className="sidebar-info">
          <span className="status-dot"></span>
          Ollama connected locally
        </div>

        <div className="sidebar-footer">
          GenAI Observability Lab
          <br />
          Version 0.2.0
        </div>

      </aside>

      <main className="main-content">

        <header className="topbar">

          <div>
            <h3>AI Workspace</h3>
            <p>Experiment with your locally hosted LLM</p>
          </div>

          <div className="model-selector">

            <label htmlFor="model">MODEL</label>

            <select
              id="model"
              value={model}
              onChange={(e) => setModel(e.target.value)}
              disabled={loading}
            >
              <option value="qwen2.5:3b">
                Qwen 2.5 3B
              </option>
            </select>

          </div>

        </header>

        <section className="chat-area">

          {messages.length === 0 && (
            <div className="welcome">

              <div className="welcome-icon">✦</div>

              <h1>Your AI workspace.</h1>

              <p>
                Ask questions, explore ideas and experiment
                with your local language model.
              </p>

            </div>
          )}

          <div className="messages">

            {messages.map((message, index) => (
              <div
                key={index}
                className={`message-row ${message.role}`}
              >

                <div className="avatar">
                  {message.role === "user" ? "U" : "✦"}
                </div>

                <div className="message-content">

                  <strong>
                    {message.role === "user"
                      ? "You"
                      : "AI Assistant"}
                  </strong>

                  <p>{message.content}</p>

                </div>

              </div>
            ))}

            {loading && (
              <div className="message-row assistant">

                <div className="avatar">✦</div>

                <div className="message-content">

                  <strong>AI Assistant</strong>

                  <p className="loading-text">
                    Generating response...
                  </p>

                </div>

              </div>
            )}

            <div ref={messagesEndRef} />

          </div>

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

        </section>

        <form
          className="input-area"
          onSubmit={sendMessage}
        >

          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Ask your AI anything..."
            rows={2}
            disabled={loading}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                e.currentTarget.form.requestSubmit();
              }
            }}
          />

          <div className="input-footer">

            <span>
              Powered by Ollama · {model}
            </span>

            {loading ? (

              <button
                type="button"
                className="stop-button"
                onClick={stopGeneration}
              >
                ■ Stop
              </button>

            ) : (

              <button
                type="submit"
                disabled={!prompt.trim()}
              >
                Send ↑
              </button>

            )}

          </div>

        </form>

      </main>

    </div>
  );
}

export default App;
