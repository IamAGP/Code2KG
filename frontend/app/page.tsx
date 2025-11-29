'use client'

import { useState } from 'react'
import RepositorySelector from '@/components/RepositorySelector'
import GraphViewer from '@/components/GraphViewer'

export default function Home() {
  const [selectedRepo, setSelectedRepo] = useState<string | null>(null)

  return (
    <main className="min-h-screen p-8">
      <div className="max-w-7xl mx-auto">
        <header className="mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Code2KG
          </h1>
          <p className="text-gray-600">
            Transform code repositories into queryable knowledge graphs
          </p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-1">
            <RepositorySelector
              onSelectRepo={setSelectedRepo}
              selectedRepo={selectedRepo}
            />
          </div>

          <div className="lg:col-span-2">
            <GraphViewer repoId={selectedRepo} />
          </div>
        </div>
      </div>
    </main>
  )
}
