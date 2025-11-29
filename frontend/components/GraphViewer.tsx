'use client'

import { useEffect, useState } from 'react'
import axios from 'axios'

interface Props {
  repoId: string | null
}

interface GraphStats {
  nodes: number
  relationships: number
  languages: string[]
}

export default function GraphViewer({ repoId }: Props) {
  const [graphStats, setGraphStats] = useState<GraphStats | null>(null)
  const [loading, setLoading] = useState(false)

  const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

  useEffect(() => {
    if (repoId) {
      fetchGraphData()
    }
  }, [repoId])

  const fetchGraphData = async () => {
    if (!repoId) return

    setLoading(true)
    try {
      const response = await axios.get(`${API_BASE}/api/repositories/${repoId}/graph`)
      setGraphStats(response.data)
    } catch (err) {
      console.error('Failed to fetch graph data:', err)
    } finally {
      setLoading(false)
    }
  }

  if (!repoId) {
    return (
      <div className="bg-white rounded-lg shadow p-8 text-center">
        <div className="text-gray-400 mb-4">
          <svg
            className="mx-auto h-24 w-24"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1}
              d="M9 20l-5.447-2.724A1 1 0 013 16.382V5.618a1 1 0 011.447-.894L9 7m0 13l6-3m-6 3V7m6 10l4.553 2.276A1 1 0 0021 18.382V7.618a1 1 0 00-.553-.894L15 4m0 13V4m0 0L9 7"
            />
          </svg>
        </div>
        <h3 className="text-lg font-medium text-gray-900 mb-2">
          No Repository Selected
        </h3>
        <p className="text-gray-500">
          Select a repository from the list or add a new one to view its knowledge graph.
        </p>
      </div>
    )
  }

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-8 text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
        <p className="text-gray-600">Loading graph data...</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold mb-4">Knowledge Graph</h2>

      {graphStats && (
        <div className="mb-6 grid grid-cols-3 gap-4">
          <div className="bg-blue-50 p-4 rounded-lg">
            <div className="text-2xl font-bold text-blue-600">{graphStats.nodes}</div>
            <div className="text-sm text-gray-600">Nodes</div>
          </div>
          <div className="bg-green-50 p-4 rounded-lg">
            <div className="text-2xl font-bold text-green-600">{graphStats.relationships}</div>
            <div className="text-sm text-gray-600">Relationships</div>
          </div>
          <div className="bg-purple-50 p-4 rounded-lg">
            <div className="text-2xl font-bold text-purple-600">{graphStats.languages.length}</div>
            <div className="text-sm text-gray-600">Languages</div>
          </div>
        </div>
      )}

      <div className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center">
        <p className="text-gray-500 mb-2">Graph visualization coming soon!</p>
        <p className="text-sm text-gray-400">
          This will display an interactive force-directed graph using D3.js
        </p>
      </div>

      <div className="mt-6">
        <h3 className="font-medium mb-2">Query the Graph</h3>
        <div className="flex gap-2">
          <input
            type="text"
            placeholder="Ask a question about the codebase..."
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button className="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 transition-colors">
            Query
          </button>
        </div>
      </div>
    </div>
  )
}
