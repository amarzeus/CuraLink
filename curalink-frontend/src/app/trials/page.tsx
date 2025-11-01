'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Heart, Search, Filter, MapPin, Users, Calendar, Star, ExternalLink } from 'lucide-react'

interface ClinicalTrial {
  nct_id: string
  title: string
  phase: string
  status: string
  conditions: string[]
  interventions: string[]
  sponsor: string
  start_date?: string
  completion_date?: string
  locations: Array<{
    facility: string
    city: string
    state: string
    country: string
  }>
  contact_email?: string
}

export default function TrialsPage() {
  const [trials, setTrials] = useState<ClinicalTrial[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [searchQuery, setSearchQuery] = useState('')
  const [filters, setFilters] = useState({
    condition: '',
    phase: '',
    status: ''
  })

  useEffect(() => {
    fetchTrials()
  }, [])

  const fetchTrials = async (query = '', condition = '', phase = '', status = '') => {
    setLoading(true)
    setError('')

    try {
      const token = localStorage.getItem('token')
      if (!token) {
        setError('Please log in to search trials')
        return
      }

      const params = new URLSearchParams()
      if (query) params.append('query', query)
      if (condition) params.append('condition', condition)
      if (phase) params.append('phase', phase)
      if (status) params.append('status', status)

      const response = await fetch(`http://localhost:8000/api/trials/search?${params}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        setTrials(data.trials || [])
      } else {
        setError('Failed to fetch trials')
      }
    } catch (err) {
      setError('Network error. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    fetchTrials(searchQuery, filters.condition, filters.phase, filters.status)
  }

  const handleFilterChange = (filterName: string, value: string) => {
    setFilters(prev => ({ ...prev, [filterName]: value }))
  }

  const clearFilters = () => {
    setFilters({ condition: '', phase: '', status: '' })
    setSearchQuery('')
    fetchTrials()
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
              <Link href="/trials" className="text-primary-600 font-medium">
                Clinical Trials
              </Link>
              <Link href="/publications" className="text-gray-600 hover:text-gray-900">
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
            Clinical Trials Search
          </h1>
          <p className="text-gray-600">
            Find clinical trials tailored to your medical condition and location
          </p>
        </div>

        {/* Search and Filters */}
        <div className="card mb-8">
          <form onSubmit={handleSearch} className="space-y-6">
            {/* Search Bar */}
            <div className="relative">
              <Search className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="input-field pl-10 text-lg"
                placeholder="Search for trials by keyword, condition, or treatment..."
              />
            </div>

            {/* Filters */}
            <div className="grid md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Medical Condition
                </label>
                <input
                  type="text"
                  value={filters.condition}
                  onChange={(e) => handleFilterChange('condition', e.target.value)}
                  className="input-field"
                  placeholder="e.g., Brain Cancer, Diabetes"
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Trial Phase
                </label>
                <select
                  value={filters.phase}
                  onChange={(e) => handleFilterChange('phase', e.target.value)}
                  className="input-field"
                >
                  <option value="">All Phases</option>
                  <option value="Phase 1">Phase 1</option>
                  <option value="Phase 2">Phase 2</option>
                  <option value="Phase 3">Phase 3</option>
                  <option value="Phase 4">Phase 4</option>
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Recruitment Status
                </label>
                <select
                  value={filters.status}
                  onChange={(e) => handleFilterChange('status', e.target.value)}
                  className="input-field"
                >
                  <option value="">All Status</option>
                  <option value="Recruiting">Recruiting</option>
                  <option value="Not yet recruiting">Not yet recruiting</option>
                  <option value="Active, not recruiting">Active, not recruiting</option>
                  <option value="Completed">Completed</option>
                </select>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center space-x-4">
              <button
                type="submit"
                disabled={loading}
                className="btn-primary disabled:opacity-50"
              >
                {loading ? 'Searching...' : 'Search Trials'}
              </button>
              <button
                type="button"
                onClick={clearFilters}
                className="btn-outline"
              >
                Clear Filters
              </button>
            </div>
          </form>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
            {error}
          </div>
        )}

        {/* Results */}
        <div className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            {trials.length} Trials Found
          </h2>
        </div>

        {/* Trials List */}
        <div className="space-y-6">
          {trials.map((trial) => (
            <div key={trial.nct_id} className="card hover:shadow-lg transition-shadow">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  {/* Trial Title and NCT ID */}
                  <div className="flex items-start justify-between mb-3">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      {trial.title}
                    </h3>
                    <div className="flex items-center space-x-2 ml-4">
                      <button className="text-gray-400 hover:text-primary-600">
                        <Star className="h-5 w-5" />
                      </button>
                    </div>
                  </div>

                  {/* Trial Metadata */}
                  <div className="flex flex-wrap items-center gap-4 mb-4 text-sm">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                      {trial.phase || 'Phase Not Specified'}
                    </span>
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                      trial.status === 'Recruiting' 
                        ? 'bg-green-100 text-green-800'
                        : 'bg-yellow-100 text-yellow-800'
                    }`}>
                      {trial.status}
                    </span>
                    <span className="text-gray-500">
                      NCT ID: {trial.nct_id}
                    </span>
                  </div>

                  {/* Conditions */}
                  {trial.conditions && trial.conditions.length > 0 && (
                    <div className="mb-3">
                      <span className="text-sm font-medium text-gray-700">Conditions: </span>
                      <span className="text-sm text-gray-600">
                        {trial.conditions.join(', ')}
                      </span>
                    </div>
                  )}

                  {/* Interventions */}
                  {trial.interventions && trial.interventions.length > 0 && (
                    <div className="mb-3">
                      <span className="text-sm font-medium text-gray-700">Interventions: </span>
                      <span className="text-sm text-gray-600">
                        {trial.interventions.slice(0, 3).join(', ')}
                        {trial.interventions.length > 3 && ` +${trial.interventions.length - 3} more`}
                      </span>
                    </div>
                  )}

                  {/* Sponsor and Dates */}
                  <div className="grid md:grid-cols-2 gap-4 mb-4 text-sm text-gray-600">
                    <div>
                      <span className="font-medium">Sponsor:</span> {trial.sponsor || 'Not specified'}
                    </div>
                    <div>
                      <span className="font-medium">Start Date:</span> {trial.start_date || 'Not specified'}
                    </div>
                  </div>

                  {/* Locations */}
                  {trial.locations && trial.locations.length > 0 && (
                    <div className="mb-4">
                      <div className="flex items-center space-x-2 text-sm text-gray-700 mb-2">
                        <MapPin className="h-4 w-4" />
                        <span className="font-medium">Locations:</span>
                      </div>
                      <div className="grid md:grid-cols-2 gap-2">
                        {trial.locations.slice(0, 4).map((location, index) => (
                          <div key={index} className="text-sm text-gray-600">
                            {location.facility && `${location.facility}, `}
                            {location.city && `${location.city}, `}
                            {location.state && `${location.state}, `}
                            {location.country}
                          </div>
                        ))}
                        {trial.locations.length > 4 && (
                          <div className="text-sm text-gray-500">
                            +{trial.locations.length - 4} more locations
                          </div>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Action Buttons */}
                  <div className="flex items-center space-x-4 pt-4 border-t border-gray-200">
                    <Link 
                      href={`/trials/${trial.nct_id}`}
                      className="text-primary-600 hover:text-primary-700 font-medium text-sm flex items-center space-x-1"
                    >
                      <span>View Details</span>
                      <ExternalLink className="h-4 w-4" />
                    </Link>
                    {trial.contact_email && (
                      <button className="text-secondary-600 hover:text-secondary-700 font-medium text-sm">
                        Contact Researcher
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* No Results */}
        {!loading && trials.length === 0 && !error && (
          <div className="text-center py-12">
            <Search className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No trials found</h3>
            <p className="text-gray-600">
              Try adjusting your search terms or filters to find more trials.
            </p>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Searching clinical trials...</p>
          </div>
        )}
      </main>
    </div>
  )
}
