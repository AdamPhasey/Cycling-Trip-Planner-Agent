import { motion } from 'framer-motion'
import {
  Bike, Route, Cloud, Hotel, Mountain, MapPin, Wallet, Zap,
  MessageSquare, Sparkles, Github, Check
} from 'lucide-react'
import BikeScene from './components/BikeScene'
import ChatDemo from './components/ChatDemo'
import './App.css'

const features = [
  {
    icon: <Route size={24} />,
    title: "Smart Route Planning",
    description: "AI-optimized routes considering distance, terrain, and your experience level."
  },
  {
    icon: <Cloud size={24} />,
    title: "Weather Integration",
    description: "Real-time forecasts with cycling suitability ratings for each day."
  },
  {
    icon: <Hotel size={24} />,
    title: "Bike-Friendly Stays",
    description: "Curated accommodations with secure bike storage and cyclist amenities."
  },
  {
    icon: <Mountain size={24} />,
    title: "Elevation Analysis",
    description: "Detailed climb profiles and difficulty assessments for every route."
  },
  {
    icon: <MapPin size={24} />,
    title: "Points of Interest",
    description: "Discover cafes, bike shops, and attractions along your route."
  },
  {
    icon: <Wallet size={24} />,
    title: "Budget Planning",
    description: "Cost estimates for accommodation, food, and activities by country."
  }
]

const steps = [
  {
    number: 1,
    title: "Describe Your Trip",
    description: "Tell the AI where you want to go, how long, and your preferences."
  },
  {
    number: 2,
    title: "AI Plans Your Route",
    description: "Our agent gathers route data, weather, and accommodations automatically."
  },
  {
    number: 3,
    title: "Get Your Itinerary",
    description: "Receive a detailed day-by-day plan with all the info you need."
  }
]

function App() {
  return (
    <div className="app">
      {/* Background effects */}
      <div className="bg-grid" />
      <div className="bg-glow bg-glow-1" />
      <div className="bg-glow bg-glow-2" />
      <div className="bg-glow bg-glow-3" />

      {/* Navigation */}
      <nav className="nav">
        <div className="nav-inner">
          <a href="#" className="nav-logo">
            <Bike size={24} />
            CycleTrip AI
          </a>
          <div className="nav-links">
            <a href="#features" className="nav-link">Features</a>
            <a href="#demo" className="nav-link">Demo</a>
            <a href="#how-it-works" className="nav-link">How it Works</a>
            <a href="http://localhost:8000/docs" target="_blank" rel="noopener noreferrer" className="nav-link">
              API Docs
            </a>
            <a href="https://github.com/AdamPhasey/Cycling-Trip-Planner-Agent" target="_blank" rel="noopener noreferrer" className="nav-link">
              <Github size={18} />
            </a>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="hero">
        <div className="container">
          <div className="hero-content">
            <motion.div
              className="hero-text"
              initial={{ opacity: 0, y: 40 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.8 }}
            >
              <span className="badge">
                <Sparkles size={14} /> AI-Powered Planning
              </span>
              <h1>
                Your Next Cycling
                <br />
                <span className="gradient-text">Adventure Awaits</span>
              </h1>
              <p>
                Plan epic multi-day cycling trips with AI. Just chat, and get personalized
                routes, weather forecasts, accommodations, and day-by-day itineraries.
              </p>
              <div className="hero-buttons">
                <a href="#demo" className="btn btn-primary">
                  Try the Demo <Zap size={18} />
                </a>
                <a href="https://github.com/AdamPhasey/Cycling-Trip-Planner-Agent" target="_blank" rel="noopener noreferrer" className="btn btn-secondary">
                  <Github size={18} /> View on GitHub
                </a>
              </div>

              <div className="hero-stats">
                <div className="stat">
                  <div className="stat-value">7</div>
                  <div className="stat-label">AI Tools</div>
                </div>
                <div className="stat">
                  <div className="stat-value">∞</div>
                  <div className="stat-label">Possible Routes</div>
                </div>
                <div className="stat">
                  <div className="stat-value">24/7</div>
                  <div className="stat-label">AI Assistance</div>
                </div>
              </div>
            </motion.div>

            <motion.div
              className="hero-visual"
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 1, delay: 0.2 }}
            >
              <BikeScene />
            </motion.div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="features" id="features">
        <div className="container">
          <motion.div
            className="section-header"
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <h2>
              Everything You Need for
              <br />
              <span className="gradient-text">Epic Bike Adventures</span>
            </h2>
            <p>
              Our AI agent automatically gathers and synthesizes data from multiple sources
              to create your perfect cycling itinerary.
            </p>
          </motion.div>

          <div className="features-grid">
            {features.map((feature, index) => (
              <motion.div
                key={feature.title}
                className="feature-card glass"
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                whileHover={{ scale: 1.02 }}
              >
                <div className="feature-icon">{feature.icon}</div>
                <h3>{feature.title}</h3>
                <p>{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Demo Section - Full Width Chat */}
      <section className="demo-section" id="demo">
        <div className="container">
          <motion.div
            className="section-header"
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <h2>
              Try It <span className="gradient-text">Now</span>
            </h2>
            <p>
              Chat with the AI trip planner below. Describe your dream cycling trip
              and watch it create a personalized itinerary.
            </p>
          </motion.div>
        </div>

        <motion.div
          className="demo-chat-full"
          initial={{ opacity: 0, y: 40 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6, delay: 0.2 }}
        >
          <ChatDemo />
        </motion.div>

        <div className="container">
          <div className="demo-features-list">
            <div className="demo-feature-item">
              <Check size={20} />
              <span>Natural language conversation</span>
            </div>
            <div className="demo-feature-item">
              <Check size={20} />
              <span>Automatic tool orchestration</span>
            </div>
            <div className="demo-feature-item">
              <Check size={20} />
              <span>Day-by-day itineraries</span>
            </div>
            <div className="demo-feature-item">
              <Check size={20} />
              <span>Multi-turn conversations</span>
            </div>
          </div>
        </div>
      </section>

      {/* How it Works */}
      <section className="how-it-works" id="how-it-works">
        <div className="container">
          <motion.div
            className="section-header"
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <h2>
              How It <span className="gradient-text">Works</span>
            </h2>
            <p>
              Our agentic AI system handles the complexity of trip planning so you can
              focus on the adventure.
            </p>
          </motion.div>

          <div className="steps">
            {steps.map((step, index) => (
              <motion.div
                key={step.number}
                className="step glass"
                initial={{ opacity: 0, y: 30 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: index * 0.15 }}
              >
                <div className="step-number">{step.number}</div>
                <h3>{step.title}</h3>
                <p>{step.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="cta">
        <div className="container">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <h2>
              Ready to <span className="gradient-text">Ride</span>?
            </h2>
            <p>
              Start planning your next cycling adventure with the power of AI.
              No more spreadsheets, just conversation.
            </p>
            <div className="cta-buttons">
              <a href="#demo" className="btn btn-primary">
                <MessageSquare size={18} /> Start Planning
              </a>
              <a href="https://github.com/AdamPhasey/Cycling-Trip-Planner-Agent" target="_blank" rel="noopener noreferrer" className="btn btn-secondary">
                <Github size={18} /> Star on GitHub
              </a>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="footer">
        <div className="container">
          <p>
            Built with <span style={{ color: '#fd79a8' }}>♥</span> using{' '}
            <a href="#">Claude AI</a> + FastAPI + React
          </p>
        </div>
      </footer>
    </div>
  )
}

export default App
