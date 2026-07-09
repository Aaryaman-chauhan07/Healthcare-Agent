//chatbox.jsx
import { useState, useRef, useEffect } from "react";
import api from "../services/api";
import jsPDF from "jspdf";

export default function ChatBox({
  chatStarted,
  setChatStarted,
  currentChat,
  messages,
  setMessages
}) {
  const [message, setMessage] = useState("");
  
  const [selectedFile, setSelectedFile] = useState(null);

  const messagesEndRef = useRef(null);

  // Auto-scroll whenever messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages]);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const typeMessage = async (text, sources, baseMessages) => {
    // Add empty AI message
    let tempMessages = [
      ...baseMessages,
      {
        role: "ai",
        text: "",
        sources: sources || []
      },
    ];
    setMessages(tempMessages);

    const words = text.split(" ");
    let currentText = "";

    for (let i = 0; i < words.length; i++) {
      currentText += words[i] + " ";

      tempMessages = [...tempMessages];

      tempMessages[tempMessages.length - 1] = {
        role: "ai",
        text: currentText,
        sources: sources || []
      };

setMessages(tempMessages);

      await new Promise((resolve) => setTimeout(resolve, 35));
    }
  };
  const downloadChat = () => {

  if (messages.length === 0) {
    alert("No chat available to download.");
    return;
  }

  const doc = new jsPDF();

  doc.setFontSize(18);
  doc.text("Healthcare AI Chat", 20, 20);

  let y = 35;

  messages.forEach((msg) => {

    const sender =
      msg.role === "user"
        ? "You"
        : "Healthcare AI";

    const lines = doc.splitTextToSize(
      `${sender}: ${msg.text}`,
      170
    );

    doc.text(lines, 20, y);

    y += lines.length * 8 + 5;

    // New page if needed
    if (y > 270) {
      doc.addPage();
      y = 20;
    }

  });

  doc.save("Healthcare_Chat.pdf");

};

  const sendMessage = async () => {
    if (!message.trim() && !selectedFile) return;

    setChatStarted(true);

    const currentMessage = message;

    // Show user's message immediately
    const userText = selectedFile
      ? `📄 ${selectedFile.name}\n${currentMessage}`
      : currentMessage;

    const updatedMessages = [
      ...messages,
      {
        role: "user",
        text: userText,
      },
    ];

    setMessages(updatedMessages);
    setMessage("");

    try {
      let res;

      if (selectedFile) {
        const formData = new FormData();

        formData.append("file", selectedFile);
        formData.append(
          "query",
          currentMessage || "Analyze this lab report"
        );

        res = await api.post("/analyze/lab", formData, {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        });

        setSelectedFile(null);
      } else {
        res = await api.post("/query", {
          query: currentMessage,
        });
        console.log("FULL RESPONSE");
console.log(res.data);
console.log("SOURCES");
console.log(res.data.sources);
      }

      await typeMessage(
        res.data.answer,
        res.data.sources,
        updatedMessages
      );
      setSelectedFile(null);
    } catch (error) {
      console.error(error);

      const errorMessage =
        error?.response?.data?.error ||
        error?.message ||
        "Server Error";

      setMessages([
        ...messages,
        {
          role: "ai",
          text: errorMessage,
        },
      ]);
    }
  };

  return (
    <div>
      <div className="messages">
        {messages.map((msg, index) => (
          <div
            key={index}
            className={
              msg.role === "user"
                ? "user-message"
                : "ai-message"
            }
          >
            <div className="message-header">
              {msg.role === "user"
                ? "👤 You"
                : "🤖 Healthcare AI"}
            </div>

            <div className="message-text">

  {msg.text}

  {msg.sources && msg.sources.length > 0 && (

    <div className="sources">

      <br />

      <strong>Sources</strong>

      {msg.sources.map((source, index) => (

        <div key={index}>

          {source.url ? (

            <a
              href={source.url}
              target="_blank"
              rel="noreferrer"
            >
              🔗 {source.title}
            </a>

          ) : (

            <div>
              📄 {source.title}
            </div>

          )}

        </div>

      ))}

    </div>

  )}

</div>
          </div>
        ))}

        <div ref={messagesEndRef}></div>
      </div>

      {selectedFile && (
        <div className="file-preview">
          📄 {selectedFile.name}
        </div>
      )}

      <div className="chat-box">
        <label
          htmlFor="fileUpload"
          className="upload-btn"
        >
          📎
        </label>

        <input
          id="fileUpload"
          type="file"
          accept=".pdf"
          style={{ display: "none" }}
          onChange={handleFileChange}
        />

        <input
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              sendMessage();
            }
          }}
          placeholder="Ask a healthcare question..."
        />

        <button onClick={sendMessage}>
          Send
        </button>
      </div>
    </div>
  );
}