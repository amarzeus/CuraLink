'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Heart, Search, MessageCircle, Plus, Users, Clock, ArrowUp, Filter } from 'lucide-react'

interface Forum {
  id: string
  title: string
  description: string
  category: string
  created_by: string
  created_at: string
  post_count: number
}

interface ForumPost {
  id: string
  forum_id: string
  user_id: string
  title: string
  content: string
  post_type: string
  parent_post_id?: string
  upvotes: number
  created_at: string
  updated_at: string
  reply_count: number
}

export default function ForumsPage() {
  const [forums, setForums] = useState<Forum[]>([])
  const [posts, setPosts] = useState<ForumPost[]>([])
  const [categories, setCategories] = useState<Array<{name: string, description: string}>>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('')
  const [viewMode, setViewMode] = useState<'forums' | 'posts'>('forums')
  const [searchQuery, setSearchQuery] = useState('')

  useEffect(() => {
    fetchForums()
    fetchCategories()
  }, [])

  const fetchForums = async (category = '') => {
    setLoading(true)
    setError('')

    try {
      const token = localStorage.getItem('token')
      if (!token) {
        setError('Please log in to view forums')
        return
      }

      const params = category ? `?category=${encodeURIComponent(category)}` : ''
      const response = await fetch(`http://localhost:8000/api/forums${params}`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        setForums(data)
      } else {
        setError('Failed to fetch forums')
      }
    } catch (err) {
      setError('Network error. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const fetchCategories = async () => {
    try {
      const token = localStorage.getItem('token')
      if (!token) return

      const response = await fetch('http://localhost:8000/api/forums/categories', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (response.ok) {
        const data = await response.json()
        setCategories(data.categories)
      }
    } catch (err) {
      console.error('Failed to fetch categories')
    }
  }

  const fetchAllPosts = async () => {
    setLoading(true)
    setError('')

    try {
      const token = localStorage.getItem('token')
      if (!token) return

      // Get posts from all forums
      const allPosts: ForumPost[] = []
      for (const forum of forums.slice(0, 5)) { // Limit to first 5 forums
        try {
          const response = await fetch(`http://localhost:8000/api/forums/${forum.id}/posts?limit=5`, {
            headers: {
              'Authorization': `Bearer ${token}`,
            },
          })

          if (response.ok) {
            const forumPosts = await response.json()
            allPosts.push(...forumPosts)
          }
        } catch (err) {
          // Continue even if one forum fails
        }
      }

      // Sort by upvotes and creation date
      allPosts.sort((a, b) => b.upvotes - a.upvotes || new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
      setPosts(allPosts.slice(0, 20)) // Limit to 20 posts
    } catch (err) {
      setError('Failed to fetch posts')
    } finally {
      setLoading(false)
    }
  }

  const handleCategoryFilter = (category: string) => {
    setSelectedCategory(category)
    fetchForums(category)
  }

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    // TODO: Implement search functionality
    console.log('Search:', searchQuery)
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    const now = new Date()
    const diffTime = Math.abs(now.getTime() - date.getTime())
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))

    if (diffDays === 1) return 'Yesterday'
    if (diffDays < 7) return `${diffDays} days ago`
    if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`
    return date.toLocaleDateString()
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
              <Link href="/publications" className="text-gray-600 hover:text-gray-900">
                Publications
              </Link>
              <Link href="/experts" className="text-gray-600 hover:text-gray-900">
                Health Experts
              </Link>
              <Link href="/forums" className="text-primary-600 font-medium">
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
            Community Forums
          </h1>
          <p className="text-gray-600">
            Connect with patients and researchers, ask questions, and share experiences
          </p>
        </div>

        {/* Search and Actions */}
        <div className="card mb-8">
          <div className="flex flex-col md:flex-row gap-4">
            <form onSubmit={handleSearch} className="flex-1 relative">
              <Search className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="input-field pl-10"
                placeholder="Search forums and discussions..."
              />
            </form>
            <div className="flex space-x-2">
              <button
                onClick={() => setViewMode('forums')}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  viewMode === 'forums'
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                Forums
              </button>
              <button
                onClick={() => {
                  setViewMode('posts')
                  fetchAllPosts()
                }}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  viewMode === 'posts'
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                Recent Posts
              </button>
            </div>
          </div>
        </div>

        {/* Category Filter */}
        {viewMode === 'forums' && categories.length > 0 && (
          <div className="mb-8">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Categories</h3>
            <div className="flex flex-wrap gap-2">
              <button
                onClick={() => handleCategoryFilter('')}
                className={`px-4 py-2 rounded-full text-sm font-medium transition-colors ${
                  !selectedCategory
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                All Categories
              </button>
              {categories.map((category) => (
                <button
                  key={category.name}
                  onClick={() => handleCategoryFilter(category.name)}
                  className={`px-4 py-2 rounded-full text-sm font-medium transition-colors ${
                    selectedCategory === category.name
                      ? 'bg-primary-600 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                >
                  {category.name}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
            {error}
          </div>
        )}

        {/* Content */}
        {viewMode === 'forums' ? (
          /* Forums View */
          <div className="grid md:grid-cols-2 gap-6">
            {forums.map((forum) => (
              <div key={forum.id} className="card hover:shadow-lg transition-shadow">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex-1">
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      {forum.title}
                    </h3>
                    <p className="text-gray-600 text-sm mb-3">
                      {forum.description}
                    </p>
                    <div className="flex items-center space-x-4 text-sm text-gray-500">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                        {forum.category}
                      </span>
                      <span className="flex items-center space-x-1">
                        <MessageCircle className="h-4 w-4" />
                        <span>{forum.post_count} posts</span>
                      </span>
                      <span className="flex items-center space-x-1">
                        <Clock className="h-4 w-4" />
                        <span>{formatDate(forum.created_at)}</span>
                      </span>
                    </div>
                  </div>
                </div>
                <div className="pt-4 border-t border-gray-200">
                  <Link 
                    href={`/forums/${forum.id}`}
                    className="text-primary-600 hover:text-primary-700 font-medium text-sm flex items-center space-x-1"
                  >
                    <span>View Forum</span>
                    <MessageCircle className="h-4 w-4" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        ) : (
          /* Posts View */
          <div className="space-y-6">
            {posts.map((post) => (
              <div key={post.id} className="card hover:shadow-lg transition-shadow">
                <div className="flex items-start space-x-4">
                  <div className="w-10 h-10 bg-secondary-100 rounded-full flex items-center justify-center flex-shrink-0">
                    <Users className="h-5 w-5 text-secondary-600" />
                  </div>
                  <div className="flex-1">
                    <div className="flex items-start justify-between mb-2">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {post.title}
                      </h3>
                      <div className="flex items-center space-x-2 ml-4">
                        <button className="flex items-center space-x-1 text-gray-500 hover:text-primary-600">
                          <ArrowUp className="h-4 w-4" />
                          <span className="text-sm">{post.upvotes}</span>
                        </button>
                      </div>
                    </div>
                    <p className="text-gray-600 mb-3 line-clamp-2">
                      {post.content}
                    </p>
                    <div className="flex items-center space-x-4 text-sm text-gray-500">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        post.post_type === 'question' 
                          ? 'bg-yellow-100 text-yellow-800'
                          : 'bg-green-100 text-green-800'
                      }`}>
                        {post.post_type === 'question' ? 'Question' : 'Answer'}
                      </span>
                      <span className="flex items-center space-x-1">
                        <MessageCircle className="h-4 w-4" />
                        <span>{post.reply_count} replies</span>
                      </span>
                      <span className="flex items-center space-x-1">
                        <Clock className="h-4 w-4" />
                        <span>{formatDate(post.created_at)}</span>
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* No Results */}
        {!loading && ((viewMode === 'forums' && forums.length === 0) || (viewMode === 'posts' && posts.length === 0)) && !error && (
          <div className="text-center py-12">
            <MessageCircle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              No {viewMode === 'forums' ? 'forums' : 'posts'} found
            </h3>
            <p className="text-gray-600">
              {viewMode === 'forums' 
                ? 'Try adjusting your category filter or be the first to create a forum!'
                : 'No recent posts found. Start a discussion in one of the forums!'
              }
            </p>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading {viewMode === 'forums' ? 'forums' : 'posts'}...</p>
          </div>
        )}
      </main>
    </div>
  )
}
