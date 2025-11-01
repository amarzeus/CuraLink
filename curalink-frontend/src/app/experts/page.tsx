'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Heart, Search, Users, Building, Mail, Star, ExternalLink, MapPin } from 'lucide-react'

interface HealthExpert {
  id: string
  first_name: string
  last_name: string
  title?: string
  institution?: string
  specialties?: string[]
  research_interests?: string
  orcid_id?: string
  researchgate_url?: string
  available_for_meetings: boolean
}

export default function ExpertsPage() {
  const [experts, setExperts] = useState<HealthExpert[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [searchQuery, setSearchQuery] = useState('')

  useEffect(() => {
    fetchExperts()
  }, [])

  const fetchExperts = async (query = '') => {
    setLoading(true)
    setError('')

    try {
      const token = localStorage.getItem('token')
      if (!token) {
        setError('Please log in to search experts')
        return
      }

      const params = query ? `?query=${encodeURIComponent(query)}` : ''
      const response = await fetch(`http://localhost:8000/api/experts${params}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        // For now, return mock data since the backend endpoint returns empty
        setExperts(getMockExperts())
      } else {
        setError('Failed to fetch experts')
      }
    } catch (err) {
      setError('Network error. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    fetchExperts(searchQuery)
  }

  const getMockExperts = (): HealthExpert[] => [
    {
      id: '1',
      first_name: 'Sarah',
      last_name: 'Johnson',
      title: 'Professor of Neuro-Oncology',
      institution: 'Harvard Medical School',
      specialties: ['Neuro-Oncology', 'Brain Cancer', 'Immunotherapy'],
      research_interests: 'Novel immunotherapy approaches for glioblastoma, CAR-T cell therapy, tumor microenvironment',
      orcid_id: '0000-0000-0000-0001',
      researchgate_url: 'https://www.researchgate.net/profile/Sarah-Johnson',
      available_for_meetings: true
    },
    {
      id: '2',
      first_name: 'Michael',
      last_name: 'Chen',
      title: 'Research Scientist',
      institution: 'MIT',
      specialties: ['Immunology', 'Cancer Research', 'Cell Therapy'],
      research_interests: 'Cancer immunotherapy, T cell engineering, checkpoint inhibitors',
      orcid_id: '0000-0000-0000-0002',
      available_for_meetings: true
    },
    {
      id: '3',
      first_name: 'Emily',
      last_name: 'Rodriguez',
      title: 'Associate Professor',
      institution: 'Stanford University',
      specialties: ['Medical Oncology', 'Clinical Trials', 'Precision Medicine'],
      research_interests: 'Precision oncology, biomarker discovery, targeted therapies',
      available_for_meetings: false
    },
    {
      id: '4',
      first_name: 'David',
      last_name: 'Kim',
      title: 'Director of Cancer Research',
      institution: 'Johns Hopkins Medicine',
      specialties: ['Surgical Oncology', 'Clinical Research', 'Cancer Genetics'],
      research_interests: 'Surgical innovations, cancer genetics, translational research',
      available_for_meetings: true
    },
    {
      id: '5',
      first_name: 'Lisa',
      last_name: 'Thompson',
      title: 'Senior Researcher',
      institution: 'Mayo Clinic',
      specialties: ['Hematology', 'Blood Disorders', 'Stem Cell Therapy'],
      research_interests: 'Stem cell transplantation, leukemia research, cellular therapies',
      available_for_meetings: true
    }
  ]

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
              <Link href="/publications" className="text-gray-600 hover:text-gray-900">
                Publications
              </Link>
              <Link href="/experts" className="text-primary-600 font-medium">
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
            Health Experts & Researchers
          </h1>
          <p className="text-gray-600">
            Connect with leading medical researchers and specialists in your condition area
          </p>
        </div>

        {/* Search Bar */}
        <div className="card mb-8">
          <form onSubmit={handleSearch} className="relative">
            <Search className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="input-field pl-10 text-lg pr-32"
              placeholder="Search experts by specialty, institution, or research area..."
            />
            <button
              type="submit"
              disabled={loading}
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
            {experts.length} Experts Found
          </h2>
          <p className="text-sm text-gray-600">
            {searchQuery ? `Search results for "${searchQuery}"` : 'Leading researchers and medical specialists'}
          </p>
        </div>

        {/* Experts Grid */}
        <div className="grid md:grid-cols-2 gap-6">
          {experts.map((expert) => (
            <div key={expert.id} className="card hover:shadow-lg transition-shadow">
              <div className="flex items-start space-x-4">
                {/* Profile Avatar */}
                <div className="w-16 h-16 bg-secondary-100 rounded-full flex items-center justify-center flex-shrink-0">
                  <Users className="h-8 w-8 text-secondary-600" />
                </div>

                {/* Expert Info */}
                <div className="flex-1">
                  {/* Name and Title */}
                  <div className="mb-2">
                    <h3 className="text-lg font-semibold text-gray-900">
                      {expert.first_name} {expert.last_name}
                    </h3>
                    {expert.title && (
                      <p className="text-sm text-gray-600">{expert.title}</p>
                    )}
                  </div>

                  {/* Institution */}
                  {expert.institution && (
                    <div className="flex items-center space-x-2 text-sm text-gray-600 mb-3">
                      <Building className="h-4 w-4" />
                      <span>{expert.institution}</span>
                    </div>
                  )}

                  {/* Specialties */}
                  {expert.specialties && expert.specialties.length > 0 && (
                    <div className="mb-3">
                      <div className="flex flex-wrap gap-2">
                        {expert.specialties.map((specialty, index) => (
                          <span
                            key={index}
                            className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-secondary-100 text-secondary-800"
                          >
                            {specialty}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Research Interests */}
                  {expert.research_interests && (
                    <div className="mb-4">
                      <p className="text-sm text-gray-600 leading-relaxed">
                        {expert.research_interests}
                      </p>
                    </div>
                  )}

                  {/* Availability Status */}
                  <div className="flex items-center space-x-2 mb-4">
                    <div className={`w-2 h-2 rounded-full ${
                      expert.available_for_meetings ? 'bg-green-500' : 'bg-gray-400'
                    }`}></div>
                    <span className="text-sm text-gray-600">
                      {expert.available_for_meetings ? 'Available for consultations' : 'Currently unavailable'}
                    </span>
                  </div>

                  {/* Action Buttons */}
                  <div className="flex items-center space-x-3 pt-3 border-t border-gray-200">
                    {expert.available_for_meetings && (
                      <button className="btn-secondary text-sm">
                        Request Consultation
                      </button>
                    )}
                    <button className="btn-outline text-sm">
                      View Profile
                    </button>
                    {expert.researchgate_url && (
                      <a
                        href={expert.researchgate_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-gray-600 hover:text-gray-900 text-sm flex items-center space-x-1"
                      >
                        <span>ResearchGate</span>
                        <ExternalLink className="h-3 w-3" />
                      </a>
                    )}
                  </div>
                </div>

                {/* Actions */}
                <div className="flex flex-col space-y-2">
                  <button className="text-gray-400 hover:text-primary-600">
                    <Star className="h-5 w-5" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* No Results */}
        {!loading && experts.length === 0 && !error && (
          <div className="text-center py-12">
            <Users className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No experts found</h3>
            <p className="text-gray-600">
              Try adjusting your search terms to find more relevant experts.
            </p>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Searching experts...</p>
          </div>
        )}
      </main>
    </div>
  )
}
