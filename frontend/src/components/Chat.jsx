import { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import './Chat.css';

const API_URL = 'http://localhost:8000';

function Chat() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hello! Ask me anything about the documentation.',
      sources: []
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [input]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await axios.post(`${API_URL}/ask`, {
        question: input,
        top_k: 5
      });

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: response.data.answer,
        sources: response.data.sources || [],
        suggestedTopics: response.data.suggested_topics || []
      }]);
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 
        'Error: Cannot connect to backend. Make sure the server is running.';
      
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: errorMessage,
        isError: true
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="chat-wrapper">
      <header className="chat-header">
        <div className="header-content">
          <div className="logo">
            <svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
              <rect width="32" height="32" rx="8" fill="url(#gradient)"/>
              <path d="M16 8L20 14H12L16 8Z" fill="white" opacity="0.9"/>
              <path d="M10 18L14 24H6L10 18Z" fill="white" opacity="0.7"/>
              <path d="M22 18L26 24H18L22 18Z" fill="white" opacity="0.7"/>
              <defs>
                <linearGradient id="gradient" x1="0" y1="0" x2="32" y2="32" gradientUnits="userSpaceOnUse">
                  <stop stopColor="#667eea"/>
                  <stop offset="1" stopColor="#764ba2"/>
                </linearGradient>
              </defs>
            </svg>
            <h1>DocuMind</h1>
          </div>
          <p className="header-subtitle">AI-Powered Documentation Assistant</p>
        </div>
      </header>

      <div className="chat-container">
        <div className="messages">
          {messages.map((msg, idx) => (
            <div key={idx} className={`message ${msg.role} ${msg.isError ? 'error' : ''}`}>
              <div className="avatar">
                {msg.role === 'user' ? (
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                    <path d="M10 10C12.7614 10 15 7.76142 15 5C15 2.23858 12.7614 0 10 0C7.23858 0 5 2.23858 5 5C5 7.76142 7.23858 10 10 10Z"/>
                    <path d="M10 12C5.58172 12 2 13.7909 2 16V20H18V16C18 13.7909 14.4183 12 10 12Z"/>
                  </svg>
                ) : (
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                    <path d="M10 0C4.477 0 0 4.477 0 10C0 15.523 4.477 20 10 20C15.523 20 20 15.523 20 10C20 4.477 15.523 0 10 0ZM10 18C5.589 18 2 14.411 2 10C2 5.589 5.589 2 10 2C14.411 2 18 5.589 18 10C18 14.411 14.411 18 10 18Z"/>
                    <path d="M10 4C8.895 4 8 4.895 8 6C8 7.105 8.895 8 10 8C11.105 8 12 7.105 12 6C12 4.895 11.105 4 10 4Z"/>
                    <path d="M10 9C8.343 9 7 10.343 7 12V13H13V12C13 10.343 11.657 9 10 9Z"/>
                  </svg>
                )}
              </div>
              <div className="content">
                {msg.role === 'assistant' ? (
                  <div className="markdown-content">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>
                ) : (
                  <p>{msg.content}</p>
                )}
              {msg.sources && msg.sources.length > 0 && (
                <div className="sources">
                  <span className="sources-label">Sources:</span>
                  <div className="sources-list">
                    {msg.sources.map((s, i) => (
                      <span key={i} className="source-badge">{s.file}</span>
                    ))}
                  </div>
                </div>
              )}
              {msg.suggestedTopics && msg.suggestedTopics.length > 0 && (
                <div className="suggested-topics">
                  <span className="topics-label">Available topics you can ask about:</span>
                  <div className="topics-list">
                    {msg.suggestedTopics.map((topic, i) => (
                      <button
                        key={i}
                        className="topic-button"
                        onClick={async () => {
                          // Convert topic to a question format
                          const question = topic.endsWith('?') ? topic : `Tell me about ${topic.toLowerCase()}`;
                          setInput(question);
                          // Wait a bit for state to update, then send
                          setTimeout(async () => {
                            if (!loading) {
                              const userMessage = { role: 'user', content: question };
                              setMessages(prev => [...prev, userMessage]);
                              setInput('');
                              setLoading(true);
                              
                              try {
                                const response = await axios.post(`${API_URL}/ask`, {
                                  question: question,
                                  top_k: 5
                                });
                                
                                setMessages(prev => [...prev, {
                                  role: 'assistant',
                                  content: response.data.answer,
                                  sources: response.data.sources || [],
                                  suggestedTopics: response.data.suggested_topics || []
                                }]);
                              } catch (error) {
                                const errorMessage = error.response?.data?.detail || 
                                  'Error: Cannot connect to backend. Make sure the server is running.';
                                
                                setMessages(prev => [...prev, {
                                  role: 'assistant',
                                  content: errorMessage,
                                  isError: true
                                }]);
                              } finally {
                                setLoading(false);
                              }
                            }
                          }, 50);
                        }}
                      >
                        {topic}
                      </button>
                    ))}
                  </div>
                </div>
              )}
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="message assistant">
              <div className="avatar">
                <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                  <path d="M10 0C4.477 0 0 4.477 0 10C0 15.523 4.477 20 10 20C15.523 20 20 15.523 20 10C20 4.477 15.523 0 10 0ZM10 18C5.589 18 2 14.411 2 10C2 5.589 5.589 2 10 2C14.411 2 18 5.589 18 10C18 14.411 14.411 18 10 18Z"/>
                  <path d="M10 4C8.895 4 8 4.895 8 6C8 7.105 8.895 8 10 8C11.105 8 12 7.105 12 6C12 4.895 11.105 4 10 4Z"/>
                  <path d="M10 9C8.343 9 7 10.343 7 12V13H13V12C13 10.343 11.657 9 10 9Z"/>
                </svg>
              </div>
              <div className="content">
                <div className="typing">
                  <span></span><span></span><span></span>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        <div className="input-box">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask a question about the documentation..."
            disabled={loading}
            rows={1}
          />
          <button 
            onClick={sendMessage} 
            disabled={loading || !input.trim()}
            className="send-button"
            aria-label="Send message"
          >
            {loading ? (
              <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                <circle cx="10" cy="10" r="8" stroke="currentColor" strokeWidth="2" fill="none" strokeDasharray="12.566 12.566">
                  <animate attributeName="stroke-dashoffset" values="0;25.133" dur="1s" repeatCount="indefinite"/>
                </circle>
              </svg>
            ) : (
              <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                <path d="M18 2L9 11L2 9L18 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" fill="none"/>
                <path d="M18 2L12 18L9 11L18 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" fill="none"/>
              </svg>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

export default Chat;

