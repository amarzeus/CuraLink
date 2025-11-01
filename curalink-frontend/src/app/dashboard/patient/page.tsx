'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { Heart, Search, Users, BookOpen, Star, MessageCircle } from 'lucide-react'

export default function PatientDashboard() {
  const [user, setUser] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // TODO: Fetch user data and recommendations
    setLoading(false)
  }, [])

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading your dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <Link href="/" className="flex items-center space-x-2">
              <Heart className="h-6 w-6 text-primary-600" />
              <span className="text-xl font-bold text-gray-900">CuraLink</span>
            </Link>
            <div className="flex items-center space-x-4">
              <Link href="/favorites" className="text-gray-600 hover:text-gray-900">
                <Star className="h-5 w-5" />
              </Link>
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center">
                  <Users className="h-4 w-4 text-primary-600" />
                </div>
                <span className="text-sm font-medium text-gray-700">Patient</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Welcome back, Patient!
          </h1>
          <p className="text-gray-600">
            Here are your personalized recommendations based on your profile
          </p>
        </div>

        {/* Quick Stats */}
        <div className="grid md:grid-cols-4 gap-6 mb-8">
          <div className="card text-center">
            <div className="text-2xl font-bold text-primary-600 mb-1">12</div>
            <div className="text-sm text-gray-600">Recommended Trials</div>
          </div>
          <div className="card text-center">
            <div className="text-2xl font-bold text-secondary-600 mb-1">8</div>
            <div className="text-sm text-gray-600">Health Experts</div>
          </div>
          <div className="card text-center">
            <div className="text-2xl font-bold text-accent-600 mb-1">24</div>
            <div className="text-sm text-gray-600">Publications</div>
          </div>
          <div className="card text-center">
            <div className="text-2xl font-bold text-gray-900 mb-1">5</div>
            <div className="text-sm text-gray-600">Saved Items</div>
          </div>
        </div>

        {/* Recommendations Grid */}
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Clinical Trials */}
          <div className="lg:col-span-2">
            <div className="card">
              <div className="flex items-center justify-between mb-6">
                <h2 className="text-xl font-semibold text-gray-900">Recommended Clinical Trials</h2>
                <Link href="/trials" className="text-primary-600 hover:text-primary-700 text-sm font-medium">
                  View All
                </Link>
              </div>
              
              <div className="space-y-4">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h3 className="font-medium text-gray-900 mb-2">
                          Novel Immunotherapy for Brain Cancer Treatment
                        </h3>
                        <p className="text-sm text-gray-600 mb-3">
                          Phase 2 trial investigating new immunotherapy approach for glioblastoma patients...
                        </p>
                        <div className="flex items-center space-x-4 text-sm text-gray-500">
                          <span>Phase 2</span>
                          <span>•</span>
                          <span>Recruiting</span>
                          <span>•</span>
                          <span>Boston, MA</span>
                        </div>
                      </div>
                      <button className="ml-4 text-primary-600 hover:text-primary-700">
                        <Star className="h-5 w-5" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Health Experts */}
            <div className="card">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-gray-900">Health Experts</h3>
                <Link href="/experts" className="text-primary-600 hover:text-primary-700 text-sm">
                  View All
                </Link>
              </div>
              
              <div className="space-y-3">
                {[1, 2].map((i) => (
                  <div key={i} className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-secondary-100 rounded-full flex items-center justify-center">
                      <Users className="h-5 w-5 text-secondary-600" />
                    </div>
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">Dr. Sarah Johnson</p>
                      <p className="text-sm text-gray-600">Neuro-Oncology Specialist</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Recent Publications */}
            <div className="card">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-gray-900">Recent Publications</h3>
                <Link href="/publications" className="text-primary-600 hover:text-primary-700 text-sm">
                  View All
                </Link>
              </div>
              
              <div className="space-y-3">
                {[1, 2].map((i) => (
                  <div key={i} className="border-l-4 border-primary-600 pl-3">
                    <p className="font-medium text-gray-900 text-sm mb-1">
                      Advances in Glioblastoma Treatment
                    </p>
                    <p className="text-xs text-gray-600">
                      Journal of Clinical Oncology • 2024
                    </p>
                  </div>
                ))}
              </div>
            </div>

            {/* Forums */}
            <div className="card">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold text-gray-900">Community Forums</h3>
                <Link href="/forums" className="text-primary-600 hover:text-primary-700 text-sm">
                  Join Discussion
                </Link>
              </div>
              
              <div className="space-y-3">
                <div className="flex items-center space-x-2 text-sm">
                  <MessageCircle className="h-4 w-4 text-gray-400" />
                  <span className="text-gray-700">Brain Cancer Support</span>
                </div>
                <div className="flex items-center space-x-2 text-sm">
                  <MessageCircle className="h-4 w-4 text-gray-400" />
                  <span className="text-gray-700">Clinical Trial Experiences</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
