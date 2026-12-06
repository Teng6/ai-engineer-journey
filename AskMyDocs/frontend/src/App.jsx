import { useState } from 'react'
import heroImg from './assets/hero.png'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import './App.css'

function App(){
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')

  async function handleAsk(){
    const response = await fetch('http://127.0.0.1:8000/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question }),
    })
    const data = await response.json()
    setAnswer(data.answer)
  }

  return (
    <div>
      <h1>Ask My Docs</h1>
      <input
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder='Ask a question'
      />
      <button onClick={handleAsk}>Ask</button>
      <p>{answer}</p>
    </div>
  )
}

export default App
