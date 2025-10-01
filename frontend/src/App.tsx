import { useState, useRef, useEffect } from 'react'
import { Send, Upload, FileText, Bot, User } from 'lucide-react'
import axios from 'axios'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import './App.css'

interface Message {
  id: string
  text: string
  sender: 'user' | 'bot'
  timestamp: Date
}

interface ChatResponse {
  response: string
  session_id: string
}

function App() {
  const [messages, setMessages] = useState<Message[]>([])
  const [inputText, setInputText] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<'chat' | 'document'>('chat')
  const [file, setFile] = useState<File | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  const API_BASE_URL = 'http://localhost:8100'

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSendMessage = async () => {
    if (!inputText.trim()) return

    const userMessage: Message = {
      id: Date.now().toString(),
      text: inputText,
      sender: 'user',
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInputText('')
    setIsLoading(true)

    try {
      const response = await axios.post<ChatResponse>(`${API_BASE_URL}/chat`, {
        message: inputText,
        session_id: sessionId
      })

      const botMessage: Message = {
        id: Date.now().toString(),
        text: response.data.response,
        sender: 'bot',
        timestamp: new Date()
      }

      setMessages(prev => [...prev, botMessage])
      if (!sessionId) {
        setSessionId(response.data.session_id)
      }
    } catch (error) {
      const errorMessage: Message = {
        id: Date.now().toString(),
        text: 'ขออภัยครับ ระบบเกิดข้อผิดพลาด กรุณาลองใหม่อีกครั้ง',
        sender: 'bot',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileUpload = async () => {
    if (!file) return

    setIsProcessing(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      await axios.post(`${API_BASE_URL}/process-document`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })

      alert('Document processed successfully!')
      setFile(null)
    } catch (error) {
      alert('Error processing document. Please try again.')
    } finally {
      setIsProcessing(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  const handleExampleClick = (example: string) => {
    setInputText(example)
    setTimeout(() => {
      inputRef.current?.focus()
    }, 100)
  }

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  }

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <h1>MEA History Chat</h1>
          <p>Ask questions about MEA history and get AI-powered answers</p>
        </header>

        <div className="tabs">
          <button
            className={`tab ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            <Bot size={16} />
            Chat with History
          </button>
          <button
            className={`tab ${activeTab === 'document' ? 'active' : ''}`}
            onClick={() => setActiveTab('document')}
          >
            <FileText size={16} />
            Process Document
          </button>
        </div>

        <div className="content">
          {activeTab === 'chat' && (
            <div className="chat-container">
              <div className="messages">
                {messages.length === 0 && (
                  <div className="welcome-message">
                    <Bot size={48} />
                    <h2>Welcome to MEA History Chat!</h2>
                    <p>Ask me anything about MEA (Metropolitan Electricity Authority) history.</p>
                    <div className="examples">
                      <p>Try asking:</p>
                      <div className="example-buttons">
                        <button
                          className="example-button"
                          onClick={() => handleExampleClick("พระบาทสมเด็จพระจุลจอมเกล้าเจ้าอยู่หัว ทรงกล่าวถึงค่าไฟฟ้าและการใช้ไฟฟ้าว่า?")}
                        >
                          พระบาทสมเด็จพระจุลจอมเกล้าเจ้าอยู่หัว ทรงกล่าวถึงค่าไฟฟ้าและการใช้ไฟฟ้าว่า?
                        </button>
                        <button
                          className="example-button"
                          onClick={() => handleExampleClick("ไฟฟ้าในเมืองไทยเริ่มครั้งแรกเมื่อไหร่?")}
                        >
                          ไฟฟ้าในเมืองไทยเริ่มครั้งแรกเมื่อไหร่?
                        </button>
                        <button
                          className="example-button"
                          onClick={() => handleExampleClick("เมืองไทยสมัยปู่ย่าตาทวดเป็นอย่างไร?")}
                        >
                          เมืองไทยสมัยปู่ย่าตาทวดเป็นอย่างไร?
                        </button>
                      </div>
                    </div>
                  </div>
                )}

                {messages.map((message) => (
                  <div key={message.id} className={`message ${message.sender}`}>
                    <div className="message-icon">
                      {message.sender === 'user' ? <User size={16} /> : <Bot size={16} />}
                    </div>
                    <div className="message-content">
                      <div className="message-text">
                        {message.sender === 'bot' ? (
                          <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {message.text}
                          </ReactMarkdown>
                        ) : (
                          message.text
                        )}
                      </div>
                      <div className="message-time">{formatTime(message.timestamp)}</div>
                    </div>
                  </div>
                ))}

                {isLoading && (
                  <div className="message bot">
                    <div className="message-icon">
                      <Bot size={16} />
                    </div>
                    <div className="message-content">
                      <div className="typing-indicator">
                        <span></span>
                        <span></span>
                        <span></span>
                      </div>
                    </div>
                  </div>
                )}

                <div ref={messagesEndRef} />
              </div>

              <div className="input-area">
                <textarea
                  ref={inputRef}
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Type your message here..."
                  rows={1}
                  disabled={isLoading}
                />
                <button
                  onClick={handleSendMessage}
                  disabled={!inputText.trim() || isLoading}
                  className="send-button"
                >
                  <Send size={16} />
                </button>
              </div>
            </div>
          )}

          {activeTab === 'document' && (
            <div className="document-container">
              <div className="document-upload">
                <h2>Process Document</h2>
                <p>Upload a document (PDF, TXT, etc.) to be processed and added to the knowledge base.</p>

                <div className="upload-area">
                  <input
                    type="file"
                    id="file-upload"
                    onChange={(e) => setFile(e.target.files?.[0] || null)}
                    accept=".pdf,.txt,.doc,.docx"
                    style={{ display: 'none' }}
                  />
                  <label htmlFor="file-upload" className="upload-label">
                    <Upload size={48} />
                    <p>{file ? file.name : 'Click to select a file or drag and drop'}</p>
                    <small>Supported formats: PDF, TXT, DOC, DOCX</small>
                  </label>
                </div>

                {file && (
                  <div className="file-info">
                    <FileText size={16} />
                    <span>{file.name}</span>
                    <span>{(file.size / 1024 / 1024).toFixed(2)} MB</span>
                  </div>
                )}

                <button
                  onClick={handleFileUpload}
                  disabled={!file || isProcessing}
                  className="process-button"
                >
                  {isProcessing ? 'Processing...' : 'Process Document'}
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default App
