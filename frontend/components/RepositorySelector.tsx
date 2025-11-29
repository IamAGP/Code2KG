'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'

interface Repository {
  id: string
  name: string
  git_url: string
  status: string
}

interface Props {
  onSelectRepo: (repoId: string | null) => void
  selectedRepo: string | null
}

export default function RepositorySelector({ onSelectRepo, selectedRepo }: Props) {
  const [repositories, setRepositories] = useState<Repository[]>([])
  const [gitUrl, setGitUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

  useEffect(() => {
    fetchRepositories()
  }, [])

  const fetchRepositories = async () => {
    try {
      const response = await axios.get(`${API_BASE}/api/repositories`)
      setRepositories(response.data)
    } catch (err) {
      console.error('Failed to fetch repositories:', err)
    }
  }

  const handleAddRepository = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')

    try {
      const response = await axios.post(`${API_BASE}/api/repositories`, {
        git_url: gitUrl,
        branch: 'main'
      })

      setRepositories([...repositories, response.data])
      setGitUrl('')
      onSelectRepo(response.data.id)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to add repository')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-xl font-semibold mb-4">Repositories</h2>

      <form onSubmit={handleAddRepository} className="mb-6">
        <div className="mb-3">
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Git Repository URL
          </label>
          <input
            type="url"
            value={gitUrl}
            onChange={(e) => setGitUrl(e.target.value)}
            placeholder="https://github.com/user/repo.git"
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            required
          />
        </div>

        {error && (
          <p className="text-red-600 text-sm mb-3">{error}</p>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-400 transition-colors"
        >
          {loading ? 'Analyzing...' : 'Add Repository'}
        </button>
      </form>

      <div className="space-y-2">
        {repositories.length === 0 ? (
          <p className="text-gray-500 text-sm text-center py-4">
            No repositories yet. Add one above!
          </p>
        ) : (
          repositories.map((repo) => (
            <button
              key={repo.id}
              onClick={() => onSelectRepo(repo.id)}
              className={`w-full text-left p-3 rounded-md transition-colors ${
                selectedRepo === repo.id
                  ? 'bg-blue-100 border-2 border-blue-500'
                  : 'bg-gray-50 border-2 border-transparent hover:bg-gray-100'
              }`}
            >
              <div className="font-medium">{repo.name}</div>
              <div className="text-xs text-gray-500 truncate">{repo.git_url}</div>
              <div className="text-xs mt-1">
                <span className={`inline-block px-2 py-1 rounded ${
                  repo.status === 'completed' ? 'bg-green-100 text-green-800' :
                  repo.status === 'processing' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-gray-100 text-gray-800'
                }`}>
                  {repo.status}
                </span>
              </div>
            </button>
          ))
        )}
      </div>
    </div>
  )
}
