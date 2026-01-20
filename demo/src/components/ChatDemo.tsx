import { useState, useRef, useCallback, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Send, Loader2, RefreshCw, Download, Share2, Check,
  Route, Mountain, Cloud, Hotel, MapPin, Wallet, Cpu,
  ToggleLeft, ToggleRight
} from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import html2pdf from 'html2pdf.js'

// Use relative URL so it goes through Vite's proxy (works with tunnels)
const API_BASE_URL = '/api'

interface Message {
  id: string
  type: 'user' | 'assistant'
  content: string
}

interface OrchestrationData {
  tools_called: string[]
  message_count: number
}

// Question types and their options
type QuestionType = 'options' | 'date' | 'text'

interface QuestionConfig {
  type: QuestionType
  options?: string[]
}

// Ordered array for priority matching (first match wins)
const QUESTION_PATTERNS: { pattern: string; config: QuestionConfig }[] = [
  // Budget must come before accommodation (both might appear in same question)
  { pattern: 'budget', config: { type: 'options', options: ['€30-50/day', '€50-80/day', '€80-120/day', '€120+/day'] } },
  // Date questions
  { pattern: 'when', config: { type: 'date' } },
  { pattern: 'date', config: { type: 'date' } },
  { pattern: 'planning to', config: { type: 'date' } },
  // Experience/fitness
  { pattern: 'experience', config: { type: 'options', options: ['Beginner', 'Intermediate', 'Advanced'] } },
  { pattern: 'level', config: { type: 'options', options: ['Beginner', 'Intermediate', 'Advanced'] } },
  { pattern: 'fitness', config: { type: 'options', options: ['Beginner', 'Intermediate', 'Advanced'] } },
  { pattern: 'beginner', config: { type: 'options', options: ['Beginner', 'Intermediate', 'Advanced'] } },
  // Accommodation
  { pattern: 'accommodation', config: { type: 'options', options: ['Camping', 'Hostel', 'Hotel', 'Mix'] } },
  { pattern: 'stay', config: { type: 'options', options: ['Camping', 'Hostel', 'Hotel', 'Mix'] } },
  { pattern: 'where to sleep', config: { type: 'options', options: ['Camping', 'Hostel', 'Hotel', 'Mix'] } },
  // Distance
  { pattern: 'distance', config: { type: 'options', options: ['40-60 km/day', '60-80 km/day', '80-100 km/day', '100+ km/day'] } },
  { pattern: 'how far', config: { type: 'options', options: ['40-60 km/day', '60-80 km/day', '80-100 km/day', '100+ km/day'] } },
  { pattern: 'kilometers', config: { type: 'options', options: ['40-60 km/day', '60-80 km/day', '80-100 km/day', '100+ km/day'] } },
  { pattern: 'km', config: { type: 'options', options: ['40-60 km/day', '60-80 km/day', '80-100 km/day', '100+ km/day'] } },
  // Other options
  { pattern: 'terrain', config: { type: 'options', options: ['Flat', 'Rolling hills', 'Mountainous', 'Mixed'] } },
  { pattern: 'pace', config: { type: 'options', options: ['Relaxed', 'Moderate', 'Challenging'] } },
  { pattern: 'bike storage', config: { type: 'options', options: ['Yes, essential', 'Nice to have', 'Not needed'] } },
  // Text questions (catch-all for POIs, special requirements, etc.)
  { pattern: 'stops', config: { type: 'text' } },
  { pattern: 'points of interest', config: { type: 'text' } },
  { pattern: 'interests', config: { type: 'text' } },
  { pattern: 'specific', config: { type: 'text' } },
  { pattern: 'requirements', config: { type: 'text' } },
  { pattern: 'anything else', config: { type: 'text' } },
]

interface FormQuestion {
  id: string
  label: string
  type: QuestionType
  options?: string[]
  answer: string
}

// Map tool names to display info
const TOOL_INFO: Record<string, { icon: React.ReactNode; label: string; description: string }> = {
  get_route: { icon: <Route size={20} />, label: 'Route Planning', description: 'Calculated optimal cycling path' },
  get_elevation_profile: { icon: <Mountain size={20} />, label: 'Elevation Analysis', description: 'Analyzed terrain difficulty' },
  get_weather: { icon: <Cloud size={20} />, label: 'Weather Forecast', description: 'Checked weather conditions' },
  find_accommodation: { icon: <Hotel size={20} />, label: 'Accommodation', description: 'Found bike-friendly stays' },
  get_points_of_interest: { icon: <MapPin size={20} />, label: 'Points of Interest', description: 'Discovered stops along route' },
  estimate_budget: { icon: <Wallet size={20} />, label: 'Budget Estimate', description: 'Calculated trip costs' },
  check_visa_requirements: { icon: <Cpu size={20} />, label: 'Visa Check', description: 'Verified travel requirements' },
}

export default function ChatDemo() {
  const [messages, setMessages] = useState<Message[]>([])
  const [conversationId, setConversationId] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [input, setInput] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [isExporting, setIsExporting] = useState(false)
  const [copied, setCopied] = useState(false)
  const [isTripComplete, setIsTripComplete] = useState(false)
  const [orchestration, setOrchestration] = useState<OrchestrationData | null>(null)
  const [formQuestions, setFormQuestions] = useState<FormQuestion[]>([])
  const [manualMode, setManualMode] = useState(false)
  const messagesRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const exportRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = useCallback(() => {
    if (messagesRef.current) {
      messagesRef.current.scrollTop = messagesRef.current.scrollHeight
    }
  }, [])

  // Extract questions from AI response and create form questions
  const extractFormQuestions = useCallback((content: string): FormQuestion[] => {
    const questions: FormQuestion[] = []
    // Match numbered questions like "1. Question?" or "1) Question?" or "1. **Question**:"
    const numberedPattern = /^\s*(\d+)[.)]\s*\*?\*?([^?\n]+\??)/gm
    const matches = [...content.matchAll(numberedPattern)]

    for (const match of matches) {
      const fullQuestion = match[2].trim().replace(/\*\*/g, '').replace(/[?:]+$/, '').trim()
      const questionLower = fullQuestion.toLowerCase()

      // Find matching question type (first match wins - order matters!)
      let config: QuestionConfig = { type: 'text' } // default to text
      for (const { pattern, config: cfg } of QUESTION_PATTERNS) {
        if (questionLower.includes(pattern)) {
          config = cfg
          break
        }
      }

      // Create short label
      let label = fullQuestion
      if (label.length > 40) {
        label = label.split(/[,\-(]/)[0].trim()
      }

      questions.push({
        id: `q-${match[1]}`,
        label,
        type: config.type,
        options: config.options,
        answer: ''
      })
    }
    return questions
  }, [])

  // Handle form answer change
  const handleFormAnswer = useCallback((questionId: string, answer: string) => {
    setFormQuestions(prev => prev.map(q =>
      q.id === questionId ? { ...q, answer } : q
    ))
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [messages, isLoading, scrollToBottom])

  // Fetch orchestration data when trip is complete
  useEffect(() => {
    if (isTripComplete && conversationId && !orchestration) {
      fetch(`${API_BASE_URL}/conversation/${conversationId}`)
        .then(res => res.json())
        .then(data => {
          setOrchestration({
            tools_called: data.tools_called || [],
            message_count: data.message_count || 0
          })
        })
        .catch(err => console.error('Failed to fetch orchestration data:', err))
    }
  }, [isTripComplete, conversationId, orchestration])

  const sendMessage = useCallback(async (messageText: string) => {
    if (!messageText.trim() || isLoading) return

    setError(null)
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      type: 'user',
      content: messageText.trim()
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      const body: { message: string; conversation_id?: string } = {
        message: messageText.trim()
      }
      if (conversationId) {
        body.conversation_id = conversationId
      }

      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      })

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`)
      }

      const data = await response.json()

      setConversationId(data.conversation_id)

      // Check if trip plan is complete (route has been generated)
      if (data.is_complete) {
        setIsTripComplete(true)
      }

      const assistantMessage: Message = {
        id: `assistant-${Date.now()}`,
        type: 'assistant',
        content: data.response
      }

      setMessages(prev => [...prev, assistantMessage])

      // Check if response contains questions and create form
      if (!data.is_complete) {
        const questions = extractFormQuestions(data.response)
        if (questions.length > 0) {
          setFormQuestions(questions)
          setManualMode(false) // Reset to form mode for new questions
        } else {
          setFormQuestions([])
        }
      } else {
        setFormQuestions([])
        setManualMode(false)
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send message')
      console.error('Chat error:', err)
    } finally {
      setIsLoading(false)
      inputRef.current?.focus()
    }
  }, [conversationId, isLoading, extractFormQuestions])

  // Submit all form answers
  const submitFormAnswers = useCallback(() => {
    const answersText = formQuestions
      .map((q, i) => `${i + 1}. ${q.label}: ${q.answer || 'Not specified'}`)
      .join('\n')

    setFormQuestions([])
    sendMessage(answersText)
  }, [formQuestions, sendMessage])

  // Check if all required questions are answered
  const canSubmitForm = formQuestions.length > 0 && formQuestions.some(q => q.answer.trim())

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    sendMessage(input)
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage(input)
    }
  }

  const resetConversation = () => {
    setMessages([])
    setConversationId(null)
    setError(null)
    setIsTripComplete(false)
    setOrchestration(null)
    setFormQuestions([])
    setManualMode(false)
    setInput('')
    inputRef.current?.focus()
  }

  const exportToPdf = async () => {
    // Find the last assistant message (the complete trip plan)
    const assistantMessages = messages.filter(m => m.type === 'assistant')
    const tripPlan = assistantMessages[assistantMessages.length - 1]?.content
    if (!tripPlan) return

    setIsExporting(true)
    try {
      // Create a styled container for PDF export
      const container = document.createElement('div')
      container.innerHTML = `
        <div style="font-family: 'Segoe UI', Arial, sans-serif; padding: 40px; background: #fff; color: #1a1a2e; max-width: 800px; margin: 0 auto;">
          <div style="text-align: center; margin-bottom: 30px; padding-bottom: 20px; border-bottom: 2px solid #00d4aa;">
            <h1 style="color: #1a1a2e; font-size: 28px; margin: 0;">🚴 Cycling Trip Plan</h1>
            <p style="color: #666; margin-top: 10px; font-size: 14px;">Generated on ${new Date().toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}</p>
          </div>
          <div class="pdf-content" style="line-height: 1.8; font-size: 14px;">
            ${formatMarkdownForPdf(tripPlan)}
          </div>
          <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #eee; text-align: center; color: #999; font-size: 12px;">
            Planned with CycleTrip AI
          </div>
        </div>
      `
      document.body.appendChild(container)

      const opt = {
        margin: [10, 10] as [number, number],
        filename: `cycling-trip-plan-${new Date().toISOString().split('T')[0]}.pdf`,
        image: { type: 'jpeg' as const, quality: 0.98 },
        html2canvas: {
          scale: 2,
          useCORS: true,
          backgroundColor: '#ffffff'
        },
        jsPDF: { unit: 'mm' as const, format: 'a4', orientation: 'portrait' as const }
      }
      await html2pdf().set(opt).from(container).save()
      document.body.removeChild(container)
    } catch (err) {
      console.error('Export error:', err)
      setError('Failed to export PDF')
    } finally {
      setIsExporting(false)
    }
  }

  // Helper to convert markdown to styled HTML for PDF
  const formatMarkdownForPdf = (markdown: string): string => {
    return markdown
      // Headers
      .replace(/^### (.*$)/gm, '<h3 style="color: #1a1a2e; font-size: 18px; margin: 25px 0 15px; border-bottom: 1px solid #eee; padding-bottom: 8px;">$1</h3>')
      .replace(/^## (.*$)/gm, '<h2 style="color: #1a1a2e; font-size: 22px; margin: 30px 0 15px; border-bottom: 2px solid #00d4aa; padding-bottom: 10px;">$1</h2>')
      .replace(/^# (.*$)/gm, '<h1 style="color: #1a1a2e; font-size: 26px; margin: 35px 0 20px;">$1</h1>')
      // Bold
      .replace(/\*\*(.*?)\*\*/g, '<strong style="color: #1a1a2e;">$1</strong>')
      // Italic
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      // Lists
      .replace(/^\- (.*$)/gm, '<li style="margin: 8px 0; padding-left: 5px;">$1</li>')
      .replace(/(<li.*<\/li>\n?)+/g, '<ul style="margin: 15px 0; padding-left: 25px;">$&</ul>')
      // Line breaks
      .replace(/\n\n/g, '</p><p style="margin: 15px 0;">')
      .replace(/\n/g, '<br/>')
      // Wrap in paragraph
      .replace(/^(.*)$/, '<p style="margin: 15px 0;">$1</p>')
  }

  const shareConversation = async () => {
    // Only share the final trip plan
    const assistantMessages = messages.filter(m => m.type === 'assistant')
    const tripPlan = assistantMessages[assistantMessages.length - 1]?.content
    if (!tripPlan) return

    const shareText = `🚴 My Cycling Trip Plan\n\n${tripPlan}\n\n---\nPlanned with CycleTrip AI`

    try {
      if (navigator.share) {
        await navigator.share({
          title: 'My Cycling Trip Plan',
          text: shareText
        })
      } else {
        await navigator.clipboard.writeText(shareText)
        setCopied(true)
        setTimeout(() => setCopied(false), 2000)
      }
    } catch (err) {
      // Fallback to clipboard
      try {
        await navigator.clipboard.writeText(shareText)
        setCopied(true)
        setTimeout(() => setCopied(false), 2000)
      } catch {
        setError('Failed to copy to clipboard')
      }
    }
  }

  // Only show export when trip plan is complete
  const canExport = !isLoading && isTripComplete

  return (
    <div className="chat-container glass">
      <div className="chat-header">
        <div className="chat-avatar">🚴</div>
        <div className="chat-header-text">
          <h4>Cycling Trip Planner</h4>
          <span>AI-powered planning</span>
        </div>
        {messages.length > 0 && (
          <button
            className="chat-reset-btn"
            onClick={resetConversation}
            title="Start new conversation"
          >
            <RefreshCw size={18} />
          </button>
        )}
      </div>

      <div className="chat-messages" ref={messagesRef}>
        <div ref={exportRef}>
        {messages.length === 0 && !isLoading && (
          <div className="chat-welcome">
            <div className="chat-welcome-icon">🚴‍♂️</div>
            <h3>Plan Your Cycling Adventure</h3>
            <p>Tell me where you want to go, and I'll help you plan the perfect multi-day cycling trip with routes, accommodations, and more.</p>
            <div className="chat-suggestions">
              <button onClick={() => sendMessage("I want to plan a 5-day cycling trip from Amsterdam to Paris")}>
                Amsterdam to Paris (5 days)
              </button>
              <button onClick={() => sendMessage("Plan a weekend bike trip along the California coast")}>
                California coast weekend
              </button>
              <button onClick={() => sendMessage("I'm a beginner cyclist, suggest a 3-day scenic route in Germany")}>
                Beginner route in Germany
              </button>
            </div>
          </div>
        )}

        <AnimatePresence>
          {messages.map((msg) => (
            <motion.div
              key={msg.id}
              initial={{ opacity: 0, y: 20, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              transition={{ duration: 0.3 }}
              className={`message ${msg.type}`}
            >
              <div className="message-avatar">
                {msg.type === 'assistant' ? '🤖' : '👤'}
              </div>
              <div className="message-content">
                {msg.type === 'assistant' ? (
                  <div className="markdown-content">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>
                ) : (
                  <div className="message-text">{msg.content}</div>
                )}
              </div>
            </motion.div>
          ))}
        </AnimatePresence>

        {isLoading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="message assistant"
          >
            <div className="message-avatar">🤖</div>
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </motion.div>
        )}

        {error && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="chat-error"
          >
            <span>⚠️ {error}</span>
            <button onClick={() => setError(null)}>Dismiss</button>
          </motion.div>
        )}
        </div>
      </div>

      {canExport && (
        <div className="chat-actions">
          <button
            className="chat-action-btn primary"
            onClick={exportToPdf}
            disabled={isExporting}
            title="Download as PDF"
          >
            {isExporting ? <Loader2 size={18} className="spin" /> : <Download size={18} />}
            {isExporting ? 'Exporting...' : 'Export PDF'}
          </button>
          <button
            className="chat-action-btn"
            onClick={shareConversation}
            title="Share conversation"
          >
            {copied ? <Check size={18} /> : <Share2 size={18} />}
            {copied ? 'Copied!' : 'Share'}
          </button>
        </div>
      )}

      {orchestration && orchestration.tools_called.length > 0 && (
        <motion.div
          className="orchestration-panel"
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          transition={{ duration: 0.4 }}
        >
          <div className="orchestration-header">
            <Cpu size={18} />
            <span>AI Orchestration</span>
            <span className="orchestration-stats">
              {orchestration.tools_called.length} tools • {orchestration.message_count} API calls
            </span>
          </div>
          <div className="orchestration-tools">
            {/* Group tools and count occurrences */}
            {Object.entries(
              orchestration.tools_called.reduce((acc, tool) => {
                acc[tool] = (acc[tool] || 0) + 1
                return acc
              }, {} as Record<string, number>)
            ).map(([tool, count], index) => {
              const info = TOOL_INFO[tool] || { icon: <Cpu size={20} />, label: tool, description: 'Tool executed' }
              return (
                <motion.div
                  key={tool}
                  className="orchestration-tool"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ duration: 0.3, delay: index * 0.1 }}
                >
                  <div className="tool-icon">{info.icon}</div>
                  <div className="tool-info">
                    <span className="tool-label">{info.label}</span>
                    <span className="tool-desc">{info.description}</span>
                  </div>
                  {count > 1 && <span className="tool-count">×{count}</span>}
                </motion.div>
              )
            })}
          </div>
        </motion.div>
      )}

      {formQuestions.length > 0 && !manualMode ? (
        <div className="form-container">
          <button
            type="button"
            className="mode-toggle"
            onClick={() => setManualMode(true)}
            title="Switch to manual text input"
          >
            <ToggleLeft size={18} />
            <span>Switch to manual input</span>
          </button>
          <div className="form-questions">
            {formQuestions.map((q) => (
              <div key={q.id} className="form-question">
                <label className="form-label">{q.label}</label>
                {q.type === 'options' && q.options && (
                  <div className="form-options">
                    {q.options.map(option => (
                      <button
                        key={option}
                        type="button"
                        className={`form-option-btn ${q.answer === option ? 'selected' : ''}`}
                        onClick={() => handleFormAnswer(q.id, option)}
                      >
                        {q.answer === option && <Check size={14} />}
                        {option}
                      </button>
                    ))}
                  </div>
                )}
                {q.type === 'date' && (
                  <input
                    type="date"
                    className="form-date-input"
                    value={q.answer}
                    onChange={(e) => handleFormAnswer(q.id, e.target.value)}
                    min={new Date().toISOString().split('T')[0]}
                  />
                )}
                {q.type === 'text' && (
                  <input
                    type="text"
                    className="form-text-input"
                    placeholder="Type your answer... (optional)"
                    value={q.answer}
                    onChange={(e) => handleFormAnswer(q.id, e.target.value)}
                  />
                )}
              </div>
            ))}
          </div>
          <button
            type="button"
            className="form-submit-btn"
            onClick={submitFormAnswers}
            disabled={!canSubmitForm || isLoading}
          >
            {isLoading ? <Loader2 size={20} className="spin" /> : <Send size={20} />}
            Submit Answers
          </button>
        </div>
      ) : (
        <form className="chat-input-container" onSubmit={handleSubmit}>
          {formQuestions.length > 0 && manualMode && (
            <button
              type="button"
              className="mode-toggle"
              onClick={() => setManualMode(false)}
              title="Switch to guided form"
            >
              <ToggleRight size={18} />
              <span>Switch to guided form</span>
            </button>
          )}
          <div className="chat-input">
            <textarea
              ref={inputRef}
              placeholder="Plan your cycling adventure... (Shift+Enter for new line)"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={isLoading}
              rows={input.includes('\n') ? Math.min(input.split('\n').length + 1, 6) : 1}
            />
            <button type="submit" disabled={isLoading || !input.trim()}>
              {isLoading ? <Loader2 size={20} className="spin" /> : <Send size={20} />}
            </button>
          </div>
          {input.includes('\n') && (
            <div className="input-hint">Press Enter to send • Shift+Enter for new line</div>
          )}
        </form>
      )}
    </div>
  )
}
