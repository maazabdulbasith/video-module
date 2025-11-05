import React, { useEffect, useRef, useState } from 'react'

export default function App() {
  const videoRef = useRef(null)
  const mediaRecorderRef = useRef(null)
  const [chunks, setChunks] = useState([])
  const [isRecording, setIsRecording] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const [result, setResult] = useState(null)
  const [status, setStatus] = useState(null)

  useEffect(() => {
    (async () => {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true })
      videoRef.current.srcObject = stream
      videoRef.current.play()
      const mediaRecorder = new MediaRecorder(stream, { mimeType: 'video/webm' })
      mediaRecorderRef.current = mediaRecorder
      mediaRecorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) setChunks(prev => [...prev, e.data])
      }
      mediaRecorder.onstop = () => {
        upload()
      }
    })()
  }, [])

  const startRecording = () => {
    setChunks([])
    mediaRecorderRef.current.start(250)
    setIsRecording(true)
  }

  const stopRecording = () => {
    mediaRecorderRef.current.stop()
    setIsRecording(false)
  }

  const upload = async () => {
    try {
      const blob = new Blob(chunks, { type: 'video/webm' })
      const form = new FormData()
      form.append('video', blob, 'recording.webm')
      const res = await fetch('/api/interviews/', { method: 'POST', body: form })
      if (!res.ok) {
        const text = await res.text()
        setResult({ error_message: `Upload failed (${res.status}): ${text}` })
        return
      }
      const data = await res.json()
      setSessionId(data.id)
      setStatus(data.status)
      poll(data.id)
    } catch (err) {
      setResult({ error_message: String(err) })
    }
  }

  const poll = async (id) => {
    const interval = setInterval(async () => {
      try {
        const res = await fetch(`/api/interviews/${id}/`)
        if (!res.ok) {
          const text = await res.text()
          clearInterval(interval)
          setResult({ error_message: `Polling failed (${res.status}): ${text}` })
          return
        }
        const data = await res.json()
        setStatus(data.status)
        if (data.status === 'completed' || data.status === 'failed') {
          clearInterval(interval)
          setResult(data)
        }
      } catch (err) {
        clearInterval(interval)
        setResult({ error_message: String(err) })
      }
    }, 1500)
  }

  return (
    <div style={{ maxWidth: 900, margin: '20px auto', fontFamily: 'system-ui, sans-serif' }}>
      <h2>AI Interview Visual Analysis</h2>
      <video ref={videoRef} style={{ width: '100%', borderRadius: 8, background: '#000' }} muted playsInline />
      <div style={{ marginTop: 12, display: 'flex', gap: 8 }}>
        <button onClick={startRecording} disabled={isRecording}>Start</button>
        <button onClick={stopRecording} disabled={!isRecording}>Stop & Upload</button>
      </div>

      {sessionId && (
        <div style={{ marginTop: 12 }}>Session: {sessionId} — Status: {status}</div>
      )}

      {result?.result && (
        <div style={{ marginTop: 16, padding: 12, border: '1px solid #ddd', borderRadius: 8 }}>
          <h3>Visual Feedback</h3>
          <pre style={{ whiteSpace: 'pre-wrap' }}>{JSON.stringify(result.result, null, 2)}</pre>
        </div>
      )}

      {result?.error_message && (
        <div style={{ color: 'red' }}>Error: {result.error_message}</div>
      )}
    </div>
  )
}


