//home.jsx
import { useState } from "react";
import Sidebar from "../components/Sidebar";
import FeatureCards from "../components/FeatureCards";
import ChatBox from "../components/ChatBox";
import jsPDF from "jspdf";

export default function Home() {

  const [chatStarted, setChatStarted] = useState(false);

  const [chats, setChats] = useState([
    {
      id: 1,
      title: "New Chat"
    }
  ]);

  const [currentChat, setCurrentChat] = useState(1);
  const [messagesByChat, setMessagesByChat] = useState({
    1: []
  });

  const createNewChat = () => {

    const id = Date.now();

    const newChat = {
      id,
      title: "New Chat"
    };
    

    setChats(prev => [newChat, ...prev]);

    setMessagesByChat(prev => ({
      ...prev,
      [id]: []
    }));

    setCurrentChat(id);

    setChatStarted(false);

  };
  const currentMessages = messagesByChat[currentChat] || [];
  const downloadChat = () => {

  if (currentMessages.length === 0) {
    alert("No chat available.");
    return;
  }

  const doc = new jsPDF();

  doc.setFontSize(18);
  doc.text("Healthcare AI Chat", 20, 20);

  let y = 35;

  currentMessages.forEach((msg) => {

    const sender =
      msg.role === "user"
        ? "You"
        : "Healthcare AI";

    const lines = doc.splitTextToSize(
      `${sender}: ${msg.text}`,
      170
    );

    doc.text(lines, 20, y);

    y += lines.length * 8 + 8;

    if (y > 270) {
      doc.addPage();
      y = 20;
    }

  });

  doc.save("Healthcare_Chat.pdf");

};

  return (

    <div className="layout">

      <Sidebar
        chats={chats}
        currentChat={currentChat}
        setCurrentChat={setCurrentChat}
        createNewChat={createNewChat}
        downloadChat={downloadChat}
      />

      <div className="content">

        <div className="dashboard">

          {currentMessages.length === 0 && (
            <>
              <div className="hero">
                <h1>How can I help with your health today?</h1>
                <p>Your AI-powered clinical companion</p>
              </div>

              <FeatureCards />
            </>
          )}
         

          <ChatBox
            chatStarted={chatStarted}
            setChatStarted={setChatStarted}

            currentChat={currentChat}

            messages={currentMessages}

            setMessages={(newMessages) => {
              setMessagesByChat(prev => ({
                ...prev,
                [currentChat]: newMessages
              }));
            }}
          />

        </div>

      </div>

    </div>

  );

}