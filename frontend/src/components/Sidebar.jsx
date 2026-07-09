export default function Sidebar({
  chats,
  currentChat,
  setCurrentChat,
  createNewChat,
  downloadChat
}) {
  return (
    <div className="sidebar">

      <h2>Healthcare AI</h2>

      <button
        className="new-chat-btn"
        onClick={createNewChat}
      >
        + New Chat
      </button>
      <button
        className="download-chat-btn"
        onClick={downloadChat}
      >
        📄 Download Chat
      </button>

      <div className="history-title">
        Recent Chats
      </div>

      <div className="chat-history">

        {chats.map(chat => (

          <div
            key={chat.id}
            className={
              currentChat === chat.id
                ? "chat-item active"
                : "chat-item"
            }
            onClick={() => setCurrentChat(chat.id)}
          >
            {chat.title}
          </div>

        ))}

      </div>

    </div>
  );
}