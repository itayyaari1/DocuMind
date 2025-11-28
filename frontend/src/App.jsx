import Chat from './components/Chat'
import './App.css'

function App() {
  return (
    <div className="app">
      <div className="header">
        <h1>🧠 DocuMind</h1>
        <p>AI Documentation Assistant</p>
      </div>
      <Chat />
    </div>
  )
}

export default App
