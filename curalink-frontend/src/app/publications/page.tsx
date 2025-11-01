'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Heart, Search, BookOpen, Calendar, Users, Star, ExternalLink, Brain } from 'lucide-react'

interface Publication {
  pubmed_id: string
  title: string
  authors: string[]
  journal: string
  publication_date?: string
  abstract: string
  doi: string
  ai_summary?: string
  keywords: string[]
}

export default function PublicationsPage() {
  const [publications, setPublications] = useState<Publication[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [searchQuery, setSearchQuery] = useState('')

  useEffect(() => {
    fetchRecentPublications()
  }, [])

  const fetchRecentPublications = async () => {
    setLoading(true)
    setError('')

    try {
      const token = localStorage.getItem('token')
      if (!token) {
        setError('Please log in to view publications')
        return
      }

      const response = await fetch('http://localhost:8000/api/publications?limit=20', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        setPublications(data.publications || [])
      } else {
        setError('Failed to fetch publications')
      }
    } catch (err) {
      setError('Network error. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const searchPublications = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!searchQuery.trim()) return

    setLoading(true)
    setError('')

    try {
      const token = localStorage.getItem('token')
      if (!token) {
        setError('Please log in to search publications')
        return
      }

      const response = await fetch(`http://localhost:8000/api/publications/search?query=${encodeURIComponent(searchQuery)}&limit=20`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        setPublications(data.publications || [])
      } else {
        setError('Failed to search publications')
      }
    } catch (err) {
      setError('Network error. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const formatDate = (dateString: string) => {
    if (!dateString) return 'Date not specified'
    
    try {
      const date = new Date(dateString)
      return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
      })
    } catch {
      return dateString
    }
  }

  const truncateText = (text: string, maxLength: number) => {
    if (text.length <= maxLength) return text
    return text.substring(0, maxLength) + '...'
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <Link href="/dashboard/patient" className="flex items-center space-x-2">
              <Heart className="h-6 w-6 text-primary-600" />
              <span className="text-xl font-bold text-gray-900">CuraLink</span>
            </Link>
            <nav className="flex items-center space-x-6">
              <Link href="/trials" className="text-gray-600 hover:text-gray-900">
                Clinical Trials
              </Link>
              <Link href="/publications" className="text-primary-600 font-medium">
                Publications
              </Link>
              <Link href="/experts" className="text-gray-600 hover:text-gray-900">
                Health Experts
              </Link>
              <Link href="/forums" className="text-gray-600 hover:text-gray-900">
                Forums
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Page Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Medical Publications
          </h1>
          <p className="text-gray-600">
            Discover the latest research with AI-powered summaries for easy understanding
          </p>
        </div>

        {/* Search Bar */}
        <div className="card mb-8">
          <form onSubmit={searchPublications} className="relative">
            <Search className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="input-field pl-10 text-lg pr-32"
              placeholder="Search publications by topic, condition, or keyword..."
            />
            <button
              type="submit"
              disabled={loading || !searchQuery.trim()}
              className="absolute right-2 top-2 btn-primary disabled:opacity-50"
            >
              {loading ? 'Searching...' : 'Search'}
            </button>
          </form>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
            {error}
          </div>
        )}

        {/* Results Header */}
        <div className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            {publications.length} Publications
          </h2>
          <p className="text-sm text-gray-600">
            {searchQuery ? `Search results for "${searchQuery}"` : 'Recent publications from top medical journals'}
          </p>
        </div>

        {/* Publications List */}
        <div className="space-y-6">
          {publications.map((pub) => (
            <div key={pub.pubmed_id} className="card hover:shadow-lg transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  {/* Title and Actions */}
                  <div className="flex items-start justify-between mb-3">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2 leading-tight">
                      {pub.title}
                    </h3>
                    <div className="flex items-center space-x-2 ml-4 flex-shrink-0">
                      <button className="text-gray-400 hover:text-primary-600">
                        <Star className="h-5 w-5" />
                      </button>
                    </div>
                  </div>

                  {/* Authors and Journal */}
                  <div className="mb-4">
                    <div className="text-sm text-gray-600 mb-1">
                      {pub.authors.slice(0, 5).join(', ')}
                      {pub.authors.length > 5 && ` +${pub.authors.length - 5} more`}
                    </div>
                    <div className="flex items-center space-x-4 text-sm text-gray-500">
                      <span className="font-medium">{pub.journal}</span>
                      <span>•</span>
                      <span>{formatDate(pub.publication_date || '')}</span>
                      <span>•</span>
                      <span>PMID: {pub.pubmed_id}</span>
                    </div>
                  </div>

                  {/* AI Summary */}
                  {pub.ai_summary && (
                    <div className="mb-4 p-4 bg-blue-50 border-l-4 border-blue-400 rounded">
                      <div className="flex items-center space-x-2 mb-2">
                        <Brain className="h-4 w-4 text-blue-600" />
                        <span className="text-sm font-medium text-blue-800">AI Summary</span>
                      </div>
                      <p className="text-sm text-blue-700 leading-relaxed">
                        {pub.ai_summary}
                      </p>
                    </div>
                  )}

                  {/* Abstract */}
                  {pub.abstract && (
                    <div className="mb-4">
                      <h4 className="text-sm font-medium text-gray-700 mb-2">Abstract</h4>
                      <p className="text-sm text-gray-600 leading-relaxed">
                        {truncateText(pub.abstract, 300)}
                        {pub.abstract.length > 300 && (
                          <Link 
                            href={`/publications/${pub.pubmed_id}`}
                            className="text-primary-600 hover:text-primary-700 ml-1"
                          >
                            Read more
                          </Link>
                        )}
                      </p>
                    </div>
                  )}

                  {/* Keywords */}
                  {pub.keywords && pub.keywords.length > 0 && (
                    <div className="mb-4">
                      <div className="flex flex-wrap gap-2">
                        {pub.keywords.slice(0, 5).map((keyword, index) => (
                          <span
                            key={index}
                            className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800"
                          >
                            {keyword}
                          </span>
                        ))}
                        {pub.keywords.length > 5 && (
                          <span className="text-xs text-gray-500">
                            +{pub.keywords.length - 5} more
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Action Buttons */}
                  <div className="flex items-center space-x-4 pt-4 border-t border-gray-200">
                    <Link 
                      href={`/publications/${pub.pubmed_id}`}
                      className="text-primary-600 hover:text-primary-700 font-medium text-sm flex items-center space-x-1"
                    >
                      <span>View Full Article</span>
                      <ExternalLink className="h-4 w-4" />
                    </Link>
                    {pub.doi && (
                      <a
                        href={`https://doi.org/${pub.doi}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-secondary-600 hover:text-secondary-700 font-medium text-sm flex items-center space-x-1"
                      >
                        <span>DOI</span>
                        <ExternalLink className="h-4 w-4" />
                      </a>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* No Results */}
        {!loading && publications.length === 0 && !error && (
          <div className="text-center py-12">
            <BookOpen className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No publications found</h3>
            <p className="text-gray-600">
              Try adjusting your search terms to find more relevant publications.
            </p>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Searching publications...</p>
          </div>
        )}
      </main>
    </div>
  )
}
