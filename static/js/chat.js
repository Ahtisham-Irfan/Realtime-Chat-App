const chatContainer = document.getElementById('chat-container');
const currentUsername = chatContainer.dataset.username;

const socket = io();

const chatWindow = document.getElementById('chat-window');
const messageInput = document.getElementById('message-input');
const sendBtn = document.getElementById('send-btn');

// Helper to scroll to bottom
const scrollToBottom = () => {
    chatWindow.scrollTop = chatWindow.scrollHeight;
};

// Small helper to avoid inserting raw HTML from other users (basic XSS guard)
const escapeHtml = (str) => {
    const div = document.createElement('div');
    div.innerText = str;
    return div.innerHTML;
};

// Handle incoming messages
socket.on('message', (data) => {
    const isSentByMe = data.username === currentUsername;

    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${isSentByMe ? 'sent' : 'received'}`;

    msgDiv.innerHTML = `
        <div class="msg-info">
            <span class="user">${escapeHtml(data.username)}</span>
            <span class="time">${escapeHtml(data.timestamp)}</span>
        </div>
        <div class="msg-text">${escapeHtml(data.msg)}</div>
    `;

    chatWindow.appendChild(msgDiv);
    scrollToBottom();
});

// Handle status updates (joins/leaves)
socket.on('status', (data) => {
    const statusDiv = document.createElement('div');
    statusDiv.className = 'status-msg';
    statusDiv.innerText = `${data.msg} (${data.timestamp})`;
    chatWindow.appendChild(statusDiv);
    scrollToBottom();
});

// Send message function
const sendMessage = () => {
    const text = messageInput.value.trim();
    if (text) {
        socket.emit('message', { msg: text });
        messageInput.value = '';
        messageInput.focus();
    }
};

// Event listeners
sendBtn.addEventListener('click', sendMessage);

messageInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendMessage();
    }
});

// Focus input on load
window.addEventListener('DOMContentLoaded', () => {
    messageInput.focus();
    scrollToBottom();
});
