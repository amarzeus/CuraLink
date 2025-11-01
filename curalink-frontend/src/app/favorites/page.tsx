'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Heart, Search, Star, ExternalLink, Trash2, BookOpen, Users, Activity } from 'lucide-react'

interface FavoriteItem {
  id: string
  item_type: string
  item_id: string
  created_at: string
  title?: string
  description?: string
}

export default function FavoritesPage() {
  const [favorites, setFavorites] = useState<FavoriteItem[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [filter, setFilter] = useState<string>('all')

  useEffect(() => {
    fetchFavorites()
  }, [filter])

  const fetchFavorites = async () => {
    setLoading(true)
    setError('')

    try {
      const token = localStorage.getItem('token')
      if (!token) {
        setError('Please log in to view your favorites')
        return
      }

      const params = filter !== 'all' ? `?item_type=${filter}` : ''
      const response = await fetch(`http://localhost:8000/api/users/favorites${params}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        // Enrich favorites with actual item data
        const enrichedFavorites = await Promise.all(
          data.map(async (fav: FavoriteItem) => {
            try {
              let itemData = {}
              
              if (fav.item_type === 'trial') {
                // Fetch trial details
                const trialResponse = await fetch(`http://localhost:8000/api/trials/${fav.item_id}`, {
                  headers: { 'Authorization': `Bearer ${token}` }
                })
                if (trialResponse.ok) {
                  const trialData = await trialResponse.json()
                  itemData = {
                    title: trialData.trial?.title || 'Unknown Trial',
                    description: trialData.trial?.conditions?.join(', ') || 'Clinical Trial'
                  }
                }
              } else if (fav.item_type === 'publication') {
                // For publications, use mock data for now
                itemData = {
                  title: 'Medical Research Publication',
                  description: 'Latest research findings'
                }
              } else if (fav.item_type === 'expert') {
                // For experts, use mock data for now
                itemData = {
                  title: 'Medical Research Expert',
                  description: 'Healthcare specialist'
                }
              }
              
              return { ...fav, ...itemData }
            } catch (err) {
              return { ...fav, title: 'Unknown Item', description: 'Details unavailable' }
            }
          })
        )
        
        setFavorites(enrichedFavorites)
      } else {
        setError('Failed to fetch favorites')
      }
    } catch (err) {
      setError('Network error. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const removeFavorite = async (favoriteId: string) => {
    try {
      const token = localStorage.getItem('token')
      if (!token) return

      const response = await fetch(`http://localhost:8000/api/users/favorites/${favoriteId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (response.ok) {
        setFavorites(prev => prev.filter(fav => fav.id !== favoriteId))
      } else {
        setError('Failed to remove favorite')
      }
    } catch (err) {
      setError('Network error. Please try again.')
    }
  }

  const getItemIcon = (itemType: string) => {
    switch (itemType) {
      case 'trial':
        return <Activity className="h-5 w-5 text-primary-600" />
      case 'publication':
        return <BookOpen className="h-5 w-5 text-secondary-600" />
      case 'expert':
        return <Users className="h-5 w-5 text-accent-600" />
      default:
        return <Star className="h-5 w-5 text-gray-400" />
    }
  }

  const getItemLink = (item: FavoriteItem) => {
    switch (item.item_type) {
      case 'trial':
        return `/trials/${item.item_id}`
      case 'publication':
        return `/publications/${item.item_id}`
      case 'expert':
        return `/experts/${item.item_id}`
      default:
        return '#'
    }
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('en-US', { 
      month: 'short', 
      day: 'numeric', 
      year: 'numeric' 
    })
  }

  const filterOptions = [
    { value: 'all', label: 'All Favorites' },
    { value: 'trial', label: 'Clinical Trials' },
    { value: 'publication', label: 'Publications' },
    { value: 'expert', label: 'Health Experts' }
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
            My Favorites
          </h1>
          <p className="text-gray-600">
            Your saved clinical trials, publications, and health experts
          </p>
        </div>

        {/* Filter Tabs */}
        <div className="card mb-8">
          <div className="flex flex-wrap gap-2">
            {filterOptions.map((option) => (
              <button
                key={option.value}
                onClick={() => setFilter(option.value)}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  filter === option.value
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {option.label}
              </button>
            ))}
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
            {error}
          </div>
        )}

        {/* Favorites List */}
        {favorites.length > 0 ? (
          <div className="space-y-4">
            {favorites.map((item) => (
              <div key={item.id} className="card hover:shadow-lg transition-shadow">
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-4 flex-1">
                    {/* Item Icon */}
                    <div className="w-12 h-12 bg-gray-50 rounded-lg flex items-center justify-center flex-shrink-0">
                      {getItemIcon(item.item_type)}
                    </div>

                    {/* Item Details */}
                    <div className="flex-1">
                      <div className="flex items-start justify-between mb-2">
                        <h3 className="text-lg font-semibold text-gray-900">
                          {item.title}
                        </h3>
                        <span className="text-sm text-gray-500 ml-4">
                          {formatDate(item.created_at)}
                        </span>
                      </div>
                      
                      <p className="text-gray-600 mb-3">
                        {item.description}
                      </p>
                      
                      <div className="flex items-center space-x-4">
                        <Link
                          href={getItemLink(item)}
                          className="text-primary-600 hover:text-primary-700 font-medium text-sm flex items-center space-x-1"
                        >
                          <span>View Details</span>
                          <ExternalLink className="h-4 w-4" />
                        </Link>
                        
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
                          {item.item_type === 'trial' && 'Clinical Trial'}
                          {item.item_type === 'publication' && 'Publication'}
                          {item.item_type === 'expert' && 'Health Expert'}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Remove Button */}
                  <div className="ml-4">
                    <button
                      onClick={() => removeFavorite(item.id)}
                      className="text-gray-400 hover:text-red-600 transition-colors"
                      title="Remove from favorites"
                    >
                      <Trash2 className="h-5 w-5" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          /* Empty State */
          <div className="text-center py-12">
            <Star className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              No favorites yet
            </h3>
            <p className="text-gray-600 mb-6">
              Start saving clinical trials, publications, and health experts that interest you.
            </p>
            <div className="flex items-center justify-center space-x-4">
              <Link href="/trials" className="btn-primary">
                Browse Trials
              </Link>
              <Link href="/publications" className="btn-outline">
                Browse Publications
              </Link>
            </div>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading your favorites...</p>
          </div>
        )}
      </main>
    </div>
  )
}
