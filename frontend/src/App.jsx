
import { useEffect, useState } from 'react'
import './App.css'

function App() {
  const [dashboard, setDashboard] = useState(null)
  const [apis, setApis] = useState([])
  const [incidents, setIncidents] = useState(null)
  const [incidentList, setIncidentList] = useState([])
  const [analytics, setAnalytics] = useState(null)
  const [health, setHealth] = useState(null)
  const [history, setHistory] = useState([])

  const [selectedApiId, setSelectedApiId] = useState('')
  const [historyFilter, setHistoryFilter] = useState('all')

  const [metricsLoading, setMetricsLoading] = useState(false)
  const [metricsError, setMetricsError] = useState('')
  const [historyLoading, setHistoryLoading] = useState(false)
  const [historyError, setHistoryError] = useState('')

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [showAddForm, setShowAddForm] = useState(false)
  const [newApiName, setNewApiName] = useState('')
  const [newApiUrl, setNewApiUrl] = useState('')
  const [addApiMessage, setAddApiMessage] = useState('')
  const [addApiMessageType, setAddApiMessageType] = useState('')
  const [addingApi, setAddingApi] = useState(false)

  const [checkingApiId, setCheckingApiId] = useState(null)
  const [checkMessages, setCheckMessages] = useState({})
  const [refreshing, setRefreshing] = useState(false)

  useEffect(() => {
    fetchDashboard()
  }, [])

  // Fetch general dashboard information
  async function fetchDashboard() {
    try {
      const [
        dashboardResponse,
        apisResponse,
        incidentsResponse,
        incidentListResponse
      ] = await Promise.all([
        fetch('http://127.0.0.1:8000/dashboard/overview'),
        fetch('http://127.0.0.1:8000/apis'),
        fetch('http://127.0.0.1:8000/incidents/statistics'),
        fetch('http://127.0.0.1:8000/incidents')
      ])

      if (
        !dashboardResponse.ok ||
        !apisResponse.ok ||
        !incidentsResponse.ok ||
        !incidentListResponse.ok
      ) {
        throw new Error('Unable to fetch backend data')
      }

      const dashboardData = await dashboardResponse.json()
      const apisData = await apisResponse.json()
      const incidentsData = await incidentsResponse.json()
      const incidentListData = await incidentListResponse.json()

      setDashboard(dashboardData)
      setApis(apisData)
      setIncidents(incidentsData)
      setIncidentList(incidentListData)

      setSelectedApiId((previousId) => {
        const existingApi = apisData.find(
          (api) => String(api.id) === String(previousId)
        )

        if (existingApi) {
          return String(existingApi.id)
        }

        return apisData.length > 0 ? String(apisData[0].id) : ''
      })

      setError('')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  // Fetch monitoring history for the selected API
  async function fetchHistory(apiId = selectedApiId) {
    if (!apiId) {
      setHistory([])
      return
    }

    try {
      setHistoryLoading(true)
      setHistoryError('')

      const response = await fetch(
        `http://127.0.0.1:8000/apis/${apiId}/history`
      )

      if (!response.ok) {
        throw new Error('Unable to fetch monitoring history')
      }

      const historyData = await response.json()
      setHistory(historyData)
    } catch (err) {
      setHistoryError(err.message)
      setHistory([])
    } finally {
      setHistoryLoading(false)
    }
  }

  // Fetch health, analytics and history for the selected API
  useEffect(() => {
    if (!selectedApiId) {
      setHealth(null)
      setAnalytics(null)
      setHistory([])
      setMetricsError('')
      setHistoryError('')
      return
    }

    async function fetchSelectedApiData() {
      try {
        setMetricsLoading(true)
        setMetricsError('')
        setHealth(null)
        setAnalytics(null)

        const [analyticsResponse, healthResponse] = await Promise.all([
          fetch(
            `http://127.0.0.1:8000/apis/${selectedApiId}/response-time-analytics`
          ),
          fetch(
            `http://127.0.0.1:8000/apis/${selectedApiId}/health-summary`
          )
        ])

        if (!analyticsResponse.ok || !healthResponse.ok) {
          throw new Error('Unable to fetch selected API information')
        }

        const analyticsData = await analyticsResponse.json()
        const healthData = await healthResponse.json()

        setAnalytics(analyticsData)
        setHealth(healthData)

        await fetchHistory(selectedApiId)
      } catch (err) {
        setMetricsError(err.message)
      } finally {
        setMetricsLoading(false)
      }
    }

    fetchSelectedApiData()
  }, [selectedApiId])

  // Add API with form validation
  async function handleAddApi(event) {
    event.preventDefault()
    setAddApiMessage('')
    setAddApiMessageType('')

    const apiName = newApiName.trim()
    const apiUrl = newApiUrl.trim()

    if (!apiName || !apiUrl) {
      setAddApiMessage('Please enter both API name and URL.')
      setAddApiMessageType('error')
      return
    }

    let parsedUrl

    try {
      parsedUrl = new URL(apiUrl)
    } catch {
      setAddApiMessage('Please enter a valid URL.')
      setAddApiMessageType('error')
      return
    }

    if (
      parsedUrl.protocol !== 'http:' &&
      parsedUrl.protocol !== 'https:'
    ) {
      setAddApiMessage('URL must start with http:// or https://.')
      setAddApiMessageType('error')
      return
    }

    if (!parsedUrl.hostname || !parsedUrl.hostname.includes('.')) {
      setAddApiMessage('Please enter a valid website address.')
      setAddApiMessageType('error')
      return
    }

    try {
      setAddingApi(true)

      const response = await fetch(
        `http://127.0.0.1:8000/apis?name=${encodeURIComponent(apiName)}&url=${encodeURIComponent(apiUrl)}`,
        { method: 'POST' }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to add API')
      }

      setAddApiMessage('API added successfully!')
      setAddApiMessageType('success')
      setNewApiName('')
      setNewApiUrl('')

      await fetchDashboard()
    } catch (err) {
      setAddApiMessage(`Error: ${err.message}`)
      setAddApiMessageType('error')
    } finally {
      setAddingApi(false)
    }
  }

  // Check an individual API
  async function handleCheckApi(apiId) {
    try {
      setCheckingApiId(apiId)

      setCheckMessages((previous) => ({
        ...previous,
        [apiId]: 'Checking API...'
      }))

      const response = await fetch(
        `http://127.0.0.1:8000/apis/${apiId}/check`,
        { method: 'POST' }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'API check failed')
      }

      const result = data.result
      const checkedAt = new Date().toLocaleTimeString()

      setCheckMessages((previous) => ({
        ...previous,
        [apiId]: `Status: ${result.status} | Response: ${result.response_time_ms} ms | Last checked: ${checkedAt}`
      }))

      await fetchDashboard()

      if (String(apiId) === String(selectedApiId)) {
        await fetchHistory(apiId)
      }
    } catch (err) {
      setCheckMessages((previous) => ({
        ...previous,
        [apiId]: `Error: ${err.message}`
      }))
    } finally {
      setCheckingApiId(null)
    }
  }

  // Refresh all monitored APIs
  async function handleRefresh() {
    setRefreshing(true)

    try {
      const results = await Promise.all(
        apis.map(async (api) => {
          try {
            const response = await fetch(
              `http://127.0.0.1:8000/apis/${api.id}/check`,
              { method: 'POST' }
            )

            const data = await response.json()

            if (!response.ok) {
              throw new Error(data.detail || 'API check failed')
            }

            const result = data.result
            const checkedAt = new Date().toLocaleTimeString()

            return [
              api.id,
              `Status: ${result.status} | Response: ${result.response_time_ms} ms | Last checked: ${checkedAt}`
            ]
          } catch (err) {
            return [api.id, `Error: ${err.message}`]
          }
        })
      )

      setCheckMessages((previous) => ({
        ...previous,
        ...Object.fromEntries(results)
      }))

      await fetchDashboard()

      if (selectedApiId) {
        await fetchHistory(selectedApiId)
      }
    } finally {
      setRefreshing(false)
    }
  }

  // Format date and time for history records
  function formatDateTime(dateValue) {
    if (!dateValue) return 'Not available'

    const date = new Date(dateValue)

    if (Number.isNaN(date.getTime())) {
      return dateValue
    }

    return date.toLocaleString()
  }

  // Filter monitoring history
  const filteredHistory = history.filter((record) => {
    if (historyFilter === 'online') {
      return record.status === 'online'
    }

    if (historyFilter === 'offline') {
      return record.status === 'offline'
    }

    if (historyFilter === 'anomalies') {
      return record.anomaly_detected === true
    }

    return true
  })

  if (loading) {
    return <div className="app-message">Loading SignalSentry...</div>
  }

  if (error) {
    return (
      <div className="app-message error-message">
        Backend connection error: {error}
      </div>
    )
  }

  const onlineCount = dashboard.online_apis || 0
  const totalCount = dashboard.total_apis || 0
  const offlineCount = Math.max(totalCount - onlineCount, 0)

  const selectedApi = apis.find(
    (api) => String(api.id) === String(selectedApiId)
  )

  return (
    <div className="dashboard">

      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">S</div>
          <h2>Signal<span>Sentry</span></h2>
        </div>

        <p className="menu-title">WORKSPACE</p>

        <nav>
          <a href="#" className="nav-link active">
            <span className="nav-icon">▦</span>
            Dashboard
          </a>

          <a href="#api-monitoring" className="nav-link">
            <span className="nav-icon">◉</span>
            API Monitoring
          </a>

          <a href="#monitoring-summary" className="nav-link">
            <span className="nav-icon">▤</span>
            Monitoring Summary
          </a>

          <a href="#api-health" className="nav-link">
            <span className="nav-icon">♥</span>
            API Health Status
          </a>

          <a href="#response-analytics" className="nav-link">
            <span className="nav-icon">▥</span>
            Analytics
          </a>

          <a href="#recent-history" className="nav-link">
            <span className="nav-icon">◷</span>
            Monitoring History
          </a>

          <a href="#recent-incidents" className="nav-link">
            <span className="nav-icon">⚑</span>
            Incidents
          </a>
        </nav>

        <div className="sidebar-bottom">
          <p className="menu-title">PREFERENCES</p>

          <a href="#" className="nav-link">
            <span className="nav-icon">⚙</span>
            Settings
          </a>

          <div className="sidebar-version">
            <span className="version-dot"></span>
            SignalSentry v1.0
          </div>
        </div>
      </aside>

      <main className="main-content">

        <header className="topbar">
          <div>
            <p className="eyebrow">OVERVIEW / MONITORING</p>
            <h1>Dashboard</h1>
            <p className="page-subtitle">
              Welcome back. Here's what's happening with your APIs.
            </p>
          </div>

          <div className="profile">
            <div className="avatar">S</div>
            <div>
              <strong>Administrator</strong>
              <span>Workspace owner</span>
            </div>
          </div>
        </header>

        <section className="welcome-panel">
          <div>
            <span className="welcome-label">SYSTEM OVERVIEW</span>
            <h2>Your APIs, under control.</h2>
            <p>
              Monitor service availability, track performance, and identify
              issues from one place.
            </p>
          </div>
          <div className="welcome-decoration">⌁</div>
        </section>

        {/* Main statistics */}
        <section className="stats-grid">

          <div className="stat-card stat-purple">
            <div className="stat-top">
              <span>Total APIs</span>
              <span className="stat-icon">◈</span>
            </div>
            <h2>{dashboard.total_apis}</h2>
            <span className="stat-description">Services monitored</span>
          </div>

          <div className="stat-card stat-green">
            <div className="stat-top">
              <span>Online APIs</span>
              <span className="stat-icon">✓</span>
            </div>
            <h2>{dashboard.online_apis}</h2>
            <span className="stat-description">Services operational</span>
          </div>

          <div className="stat-card stat-red">
            <div className="stat-top">
              <span>Open Incidents</span>
              <span className="stat-icon">⚑</span>
            </div>
            <h2>{incidents.open_incidents}</h2>
            <span className="stat-description">
              {incidents.resolved_incidents} incidents resolved
            </span>
          </div>

          <div className="stat-card stat-cyan">
            <div className="stat-top">
              <span>Overall Reliability</span>
              <span className="stat-icon">◎</span>
            </div>
            <h2>{dashboard.uptime_percentage}%</h2>
            <span className="stat-description">Overall uptime</span>
          </div>

        </section>

        {/* API Monitoring */}
        <section className="content-panel" id="api-monitoring">

          <div className="panel-heading">
            <div>
              <span className="panel-kicker">YOUR SERVICES</span>
              <h2>API Monitoring</h2>
              <p>Manage and check the health of your monitored APIs.</p>
            </div>

            <div className="panel-actions">
              <button
                className="secondary-button"
                onClick={handleRefresh}
                disabled={refreshing}
              >
                {refreshing ? 'Checking...' : '↻ Refresh'}
              </button>

              <button
                className="primary-button"
                onClick={() => {
                  setShowAddForm(!showAddForm)
                  setAddApiMessage('')
                  setAddApiMessageType('')
                }}
              >
                {showAddForm ? 'Close Form' : '+ Add API'}
              </button>
            </div>
          </div>

          {showAddForm && (
            <form
              className="add-api-form"
              onSubmit={handleAddApi}
              noValidate
            >
              <h3>Add a new API</h3>

              <label>API Name</label>
              <input
                type="text"
                placeholder="For example: Google"
                value={newApiName}
                onChange={(e) => setNewApiName(e.target.value)}
                required
              />

              <label>API URL</label>
              <input
                type="url"
                placeholder="https://example.com"
                value={newApiUrl}
                onChange={(e) => setNewApiUrl(e.target.value)}
                required
              />

              <button
                type="submit"
                className="primary-button"
                disabled={addingApi}
              >
                {addingApi ? 'Adding...' : 'Save API'}
              </button>

              {addApiMessage && (
                <p
                  className={`add-api-message ${addApiMessageType}`}
                  role="status"
                >
                  {addApiMessage}
                </p>
              )}
            </form>
          )}

          <div className="service-summary">
            <div>
              <span className="summary-dot online-dot"></span>
              <strong>{onlineCount}</strong>
              <span>Online</span>
            </div>
            <div>
              <span className="summary-dot offline-dot"></span>
              <strong>{offlineCount}</strong>
              <span>Offline</span>
            </div>
            <div>
              <strong>{totalCount}</strong>
              <span>Total services</span>
            </div>
          </div>

          <div className="api-table">
            <div className="table-header">
              <span>API NAME</span>
              <span>ENDPOINT URL</span>
              <span>STATUS</span>
              <span>ID</span>
              <span>ACTION</span>
            </div>

            {apis.length === 0 ? (
              <p className="empty-state">No APIs added yet.</p>
            ) : (
              apis.map((api) => (
                <div className="api-row" key={api.id}>
                  <strong>{api.name}</strong>
                  <span className="api-url">{api.url}</span>

                  <span className={
                    api.status === 'online'
                      ? 'status-pill online-pill'
                      : 'status-pill offline-pill'
                  }>
                    <span className="status-dot"></span>
                    {api.status}
                  </span>

                  <span className="api-id">#{api.id}</span>

                  <button
                    className="check-button"
                    onClick={() => handleCheckApi(api.id)}
                    disabled={checkingApiId !== null || refreshing}
                  >
                    {checkingApiId === api.id ? 'Checking...' : 'Check Now'}
                  </button>

                  {checkMessages[api.id] && (
                    <p className="check-message">
                      {checkMessages[api.id]}
                    </p>
                  )}
                </div>
              ))
            )}
          </div>
        </section>

        {/* Monitoring Summary */}
        <section className="content-panel" id="monitoring-summary">
          <div className="panel-heading">
            <div>
              <span className="panel-kicker">ACTIVITY</span>
              <h2>Monitoring Summary</h2>
              <p>Monitoring activity recorded by your system.</p>
            </div>
          </div>

          <section className="stats-grid compact-grid">
            <div className="stat-card">
              <div className="stat-top"><span>Total Checks</span><span className="stat-icon">↻</span></div>
              <h2>{dashboard.total_checks}</h2>
              <span className="stat-description">Monitoring executions</span>
            </div>

            <div className="stat-card">
              <div className="stat-top"><span>Successful Checks</span><span className="stat-icon">✓</span></div>
              <h2 className="green-text">{dashboard.successful_checks}</h2>
              <span className="stat-description">Successful responses</span>
            </div>

            <div className="stat-card">
              <div className="stat-top"><span>Total Anomalies</span><span className="stat-icon">⌁</span></div>
              <h2 className="red-text">{dashboard.total_anomalies}</h2>
              <span className="stat-description">Detected anomalies</span>
            </div>

            <div className="stat-card">
              <div className="stat-top"><span>Resolved Incidents</span><span className="stat-icon">✓</span></div>
              <h2 className="cyan-text">{incidents.resolved_incidents}</h2>
              <span className="stat-description">Successfully resolved</span>
            </div>
          </section>
        </section>

        {/* API Health */}
        <section className="content-panel" id="api-health">
          <div className="panel-heading">
            <div>
              <span className="panel-kicker">SERVICE CONDITION</span>
              <h2>API Health Status</h2>
              <p>
                Health information for the API you select below.
              </p>
            </div>

            <div className="api-selector">
              <label htmlFor="health-api-select">Select API</label>
              <select
                id="health-api-select"
                value={selectedApiId}
                onChange={(e) => setSelectedApiId(e.target.value)}
                disabled={apis.length === 0}
              >
                {apis.length === 0 ? (
                  <option value="">No APIs available</option>
                ) : (
                  apis.map((api) => (
                    <option key={api.id} value={String(api.id)}>
                      {api.name}
                    </option>
                  ))
                )}
              </select>
            </div>
          </div>

          {metricsLoading ? (
            <p className="empty-state">Loading selected API information...</p>
          ) : metricsError ? (
            <p className="empty-state error-message">{metricsError}</p>
          ) : health ? (
            <>
              <div className="selected-api-label">
                Selected API: <strong>{selectedApi?.name || health.api_name}</strong>
              </div>

              <section className="stats-grid compact-grid">
                <div className="stat-card">
                  <div className="stat-top"><span>API Name</span><span className="stat-icon">◈</span></div>
                  <h2 className="health-value">{health.api_name}</h2>
                  <span className="stat-description">Monitored service</span>
                </div>

                <div className="stat-card">
                  <div className="stat-top"><span>Health</span><span className="stat-icon">♥</span></div>
                  <h2 className={health.health === 'healthy' ? 'green-text' : 'red-text'}>
                    {health.health.toUpperCase()}
                  </h2>
                  <span className="stat-description">Current API health</span>
                </div>

                <div className="stat-card">
                  <div className="stat-top"><span>API Status</span><span className="stat-icon">●</span></div>
                  <h2 className={health.status === 'online' ? 'green-text' : 'red-text'}>
                    {health.status.toUpperCase()}
                  </h2>
                  <span className="stat-description">Service availability</span>
                </div>

                <div className="stat-card">
                  <div className="stat-top"><span>API Uptime</span><span className="stat-icon">◎</span></div>
                  <h2 className="cyan-text">{health.uptime_percentage}%</h2>
                  <span className="stat-description">Overall uptime</span>
                </div>
              </section>
            </>
          ) : (
            <p className="empty-state">Add an API to view its health information.</p>
          )}
        </section>

        {/* Analytics */}
        <section className="content-panel" id="response-analytics">
          <div className="panel-heading">
            <div>
              <span className="panel-kicker">PERFORMANCE</span>
              <h2>Response Time Analytics</h2>
              <p>
                Performance information for your selected API.
              </p>
            </div>
          </div>

          {metricsLoading ? (
            <p className="empty-state">Loading response analytics...</p>
          ) : metricsError ? (
            <p className="empty-state error-message">{metricsError}</p>
          ) : analytics ? (
            <>
              <div className="selected-api-label">
                Analytics for: <strong>{selectedApi?.name || health?.api_name}</strong>
              </div>

              <section className="stats-grid compact-grid">
                <div className="stat-card">
                  <div className="stat-top"><span>Average Response</span><span className="stat-icon">◷</span></div>
                  <h2 className="cyan-text">{analytics.average_response_time_ms} ms</h2>
                  <span className="stat-description">Average response time</span>
                </div>

                <div className="stat-card">
                  <div className="stat-top"><span>Minimum Response</span><span className="stat-icon">↗</span></div>
                  <h2 className="green-text">{analytics.minimum_response_time_ms} ms</h2>
                  <span className="stat-description">Fastest response</span>
                </div>

                <div className="stat-card">
                  <div className="stat-top"><span>Maximum Response</span><span className="stat-icon">↘</span></div>
                  <h2 className="red-text">{analytics.maximum_response_time_ms} ms</h2>
                  <span className="stat-description">Slowest response</span>
                </div>

                <div className="stat-card">
                  <div className="stat-top"><span>Fast Checks</span><span className="stat-icon">⚡</span></div>
                  <h2 className="green-text">{analytics.fast_checks}</h2>
                  <span className="stat-description">Fast API responses</span>
                </div>

                <div className="stat-card">
                  <div className="stat-top"><span>Slow Checks</span><span className="stat-icon">◷</span></div>
                  <h2 className="red-text">{analytics.slow_checks}</h2>
                  <span className="stat-description">Slow API responses</span>
                </div>

                <div className="stat-card">
                  <div className="stat-top"><span>Very Slow Checks</span><span className="stat-icon">!</span></div>
                  <h2 className="red-text">{analytics.very_slow_checks}</h2>
                  <span className="stat-description">Very slow API responses</span>
                </div>
              </section>
            </>
          ) : (
            <p className="empty-state">Add an API to view response analytics.</p>
          )}
        </section>

        {/* Recent Monitoring History */}
        <section className="content-panel" id="recent-history">
          <div className="panel-heading">
            <div>
              <span className="panel-kicker">MONITORING RECORDS</span>
              <h2>Recent Monitoring History</h2>
              <p>
                Review previous checks and performance records for your selected API.
              </p>
            </div>

            <span className="incident-count">
              {filteredHistory.length} of {history.length} records
            </span>
          </div>

          <div className="selected-api-label">
            History for: <strong>{selectedApi?.name || 'No API selected'}</strong>
          </div>

          {/* History Filter */}
          <div className="api-selector history-filter">
            <label htmlFor="history-filter-select">Filter History</label>
            <select
              id="history-filter-select"
              value={historyFilter}
              onChange={(e) => setHistoryFilter(e.target.value)}
            >
              <option value="all">All Records</option>
              <option value="online">Online</option>
              <option value="offline">Offline</option>
              <option value="anomalies">Anomalies</option>
            </select>
          </div>

          {historyLoading ? (
            <p className="empty-state">Loading monitoring history...</p>
          ) : historyError ? (
            <p className="empty-state error-message">{historyError}</p>
          ) : filteredHistory.length === 0 ? (
            <p className="empty-state">
              No records found for this filter.
            </p>
          ) : (
            <div style={{ width: '100%', overflowX: 'auto' }}>
              <div
                style={{
                  minWidth: '850px',
                  display: 'grid',
                  gridTemplateColumns: '0.6fr 0.9fr 0.8fr 1fr 0.8fr 1fr',
                  gap: '12px',
                  padding: '15px 12px',
                  borderBottom: '1px solid rgba(255,255,255,0.1)',
                  color: '#9ca3af',
                  fontSize: '11px',
                  fontWeight: '700',
                  letterSpacing: '0.7px'
                }}
              >
                <span>CHECK ID</span>
                <span>STATUS</span>
                <span>HTTP CODE</span>
                <span>RESPONSE TIME</span>
                <span>PERFORMANCE</span>
                <span>CHECKED AT</span>
              </div>

              {filteredHistory.map((record) => (
                <div
                  key={record.id}
                  style={{
                    minWidth: '850px',
                    display: 'grid',
                    gridTemplateColumns: '0.6fr 0.9fr 0.8fr 1fr 0.8fr 1fr',
                    gap: '12px',
                    alignItems: 'center',
                    padding: '16px 12px',
                    borderBottom: '1px solid rgba(255,255,255,0.06)',
                    fontSize: '13px'
                  }}
                >
                  <strong>#{record.id}</strong>

                  <span className={
                    record.status === 'online'
                      ? 'status-pill online-pill'
                      : 'status-pill offline-pill'
                  }>
                    <span className="status-dot"></span>
                    {record.status}
                  </span>

                  <span>{record.status_code ?? 'N/A'}</span>

                  <span>
                    {record.response_time_ms != null
                      ? `${record.response_time_ms} ms`
                      : 'N/A'}
                  </span>

                  <span className={
                    record.performance === 'fast'
                      ? 'green-text'
                      : 'red-text'
                  }>
                    {record.performance || 'N/A'}
                  </span>

                  <span style={{ color: '#aeb5c7', fontSize: '12px' }}>
                    {formatDateTime(record.checked_at)}
                  </span>

                  {record.anomaly_detected && (
                    <div
                      style={{
                        gridColumn: '2 / -1',
                        color: '#fbbf24',
                        fontSize: '12px',
                        paddingTop: '2px'
                      }}
                    >
                      ⚠ Anomaly detected · Severity: {record.anomaly_severity}
                      {record.latency_spike ? ' · Latency spike' : ''}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Incidents */}
        <section className="content-panel" id="recent-incidents">
          <div className="panel-heading">
            <div>
              <span className="panel-kicker">ISSUE TRACKING</span>
              <h2>Recent Incidents</h2>
              <p>Review incidents detected by your monitoring system.</p>
            </div>
            <span className="incident-count">
              {incidentList.length} records
            </span>
          </div>

          {incidentList.length === 0 ? (
            <p className="empty-state">
              No incidents recorded. Everything looks quiet.
            </p>
          ) : (
            <div className="api-table incident-table">
              <div className="table-header">
                <span>ID</span>
                <span>SEVERITY</span>
                <span>STATUS</span>
                <span>API ID</span>
              </div>

              {incidentList.map((incident) => (
                <div className="api-row" key={incident.id}>
                  <strong>#{incident.id}</strong>
                  <span className="severity-text">{incident.severity}</span>
                  <span>{incident.status}</span>
                  <span>#{incident.api_id}</span>
                  <p>{incident.message}</p>
                </div>
              ))}
            </div>
          )}
        </section>

        <footer>
          SignalSentry © 2026 · Intelligent API Monitoring
        </footer>

      </main>
    </div>
  )
}

export default App
