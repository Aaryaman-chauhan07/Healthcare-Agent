import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import api from '../services/api'

export default function ReportPage() {
  const { id } = useParams()
  const [report, setReport] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get(`/report/${id}`)
      .then(res => setReport(res.data))
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return <p style={{ padding: 40 }}>Loading report...</p>
  if (!report?.success) return <p style={{ padding: 40 }}>Report not found.</p>

  const copyLink = () => {
    navigator.clipboard.writeText(window.location.href)
    alert('Link copied!')
  }

  return (
    <div style={{ maxWidth: 700, margin: '40px auto', padding: '0 20px', fontFamily: 'Arial' }}>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <h1 style={{ fontSize: 22, margin: 0 }}>Lab Report Result</h1>
          <p style={{ color: '#6b7280', fontSize: 13, marginTop: 4 }}>
            {report.filename} · {new Date(report.created_at).toLocaleString()}
          </p>
        </div>
        <button
          onClick={copyLink}
          style={{ background: '#2563eb', color: '#fff', border: 'none', borderRadius: 8, padding: '10px 16px', cursor: 'pointer' }}
        >
          🔗 Copy link
        </button>
      </div>

      <div style={{ background: '#f0fdf4', border: '1px solid #86efac', borderRadius: 10, padding: 16, marginBottom: 20 }}>
        <p style={{ fontSize: 14 }}>
          Overall extraction confidence: <b>{report.overall_confidence}%</b>
        </p>
      </div>

      {report.abnormal_findings?.length > 0 && (
        <div style={{ marginBottom: 20 }}>
          <h2 style={{ fontSize: 16, marginBottom: 10 }}>⚠️ Abnormal Findings</h2>
          {report.abnormal_findings.map((f, i) => (
            <div key={i} style={{ background: '#fff8e1', border: '1px solid #fbbf24', borderRadius: 8, padding: 12, marginBottom: 8, fontSize: 14 }}>
              <b>{f.test.toUpperCase()}</b>: {f.value} {f.unit} — <b style={{ color: f.flag === 'HIGH' ? '#dc2626' : '#d97706' }}>{f.flag}</b>
              <br />
              <small>Normal: {f.normal_range}</small>
              {f.range_source_url && (
                <> · <a href={f.range_source_url} target="_blank" rel="noreferrer" style={{ color: '#2563eb' }}>{f.range_source}</a></>
              )}
            </div>
          ))}
        </div>
      )}

      {report.normal_findings?.length > 0 && (
        <div style={{ marginBottom: 20 }}>
          <h2 style={{ fontSize: 16, marginBottom: 10 }}>✅ Normal Values</h2>
          {report.normal_findings.map((f, i) => (
            <div key={i} style={{ background: '#f0fdf4', border: '1px solid #86efac', borderRadius: 8, padding: 12, marginBottom: 8, fontSize: 14 }}>
              <b>{f.test.toUpperCase()}</b>: {f.value} {f.unit} ✓
            </div>
          ))}
        </div>
      )}

      <div style={{ marginBottom: 20 }}>
        <h2 style={{ fontSize: 16, marginBottom: 10 }}>🤖 AI Explanation</h2>
        <div style={{ background: '#f8fafc', borderRadius: 10, padding: 16, fontSize: 14, lineHeight: 1.8, whiteSpace: 'pre-wrap' }}>
          {report.answer}
        </div>
      </div>

      <p style={{ fontSize: 12, color: '#9ca3af', textAlign: 'center' }}>
        ⚠️ For informational purposes only. Always consult a qualified healthcare provider.
      </p>

    </div>
  )
}