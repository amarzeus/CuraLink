import Link from 'next/link'
import { ArrowRight, Users, Microscope, Heart } from 'lucide-react'

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-teal-50">
      {/* Navigation */}
      <nav className="flex justify-between items-center px-6 py-4 bg-white/80 backdrop-blur-sm border-b border-gray-200">
        <div className="flex items-center space-x-2">
          <Heart className="h-8 w-8 text-primary-600" />
          <span className="text-2xl font-bold text-gray-900">CuraLink</span>
        </div>
        <div className="flex items-center space-x-4">
          <Link href="/login" className="text-gray-600 hover:text-gray-900 transition-colors">
            Sign In
          </Link>
          <Link href="/signup" className="btn-primary">
            Get Started
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="max-w-7xl mx-auto px-6 py-16">
        <div className="text-center mb-16">
          <h1 className="text-5xl font-bold text-gray-900 mb-6 leading-tight">
            Connecting Patients and Researchers
            <span className="block text-primary-600">Through Medical Innovation</span>
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Discover relevant clinical trials, cutting-edge research publications, and connect with health experts in our AI-powered platform designed to advance medical breakthroughs together.
          </p>
          
          {/* User Type Selection */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <Link 
              href="/signup/patient" 
              className="group bg-white hover:bg-gray-50 border-2 border-primary-600 text-primary-600 font-semibold py-4 px-8 rounded-xl transition-all duration-200 shadow-lg hover:shadow-xl flex items-center space-x-3"
            >
              <Users className="h-6 w-6" />
              <span>I'm a Patient or Caregiver</span>
              <ArrowRight className="h-5 w-5 group-hover:translate-x-1 transition-transform" />
            </Link>
            
            <Link 
              href="/signup/researcher" 
              className="group bg-primary-600 hover:bg-primary-700 text-white font-semibold py-4 px-8 rounded-xl transition-all duration-200 shadow-lg hover:shadow-xl flex items-center space-x-3"
            >
              <Microscope className="h-6 w-6" />
              <span>I'm a Researcher</span>
              <ArrowRight className="h-5 w-5 group-hover:translate-x-1 transition-transform" />
            </Link>
          </div>
        </div>

        {/* Features Grid */}
        <div className="grid md:grid-cols-3 gap-8 mb-16">
          <div className="card text-center">
            <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
              <Users className="h-6 w-6 text-primary-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">For Patients</h3>
            <p className="text-gray-600">
              Find clinical trials tailored to your condition, connect with health experts, and access the latest medical research in simple, understandable language.
            </p>
          </div>

          <div className="card text-center">
            <div className="w-12 h-12 bg-secondary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
              <Microscope className="h-6 w-6 text-secondary-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">For Researchers</h3>
            <p className="text-gray-600">
              Discover collaborators, manage clinical trials, share publications, and engage with patients to advance medical research together.
            </p>
          </div>

          <div className="card text-center">
            <div className="w-12 h-12 bg-accent-100 rounded-lg flex items-center justify-center mx-auto mb-4">
              <Heart className="h-6 w-6 text-accent-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">AI-Powered</h3>
            <p className="text-gray-600">
              Our intelligent system provides personalized recommendations, summarizes complex medical content, and connects the right people at the right time.
            </p>
          </div>
        </div>

        {/* Stats Section */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-8">
          <div className="grid md:grid-cols-4 gap-8 text-center">
            <div>
              <div className="text-3xl font-bold text-primary-600 mb-2">10,000+</div>
              <div className="text-gray-600">Clinical Trials</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-secondary-600 mb-2">50,000+</div>
              <div className="text-gray-600">Research Papers</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-accent-600 mb-2">5,000+</div>
              <div className="text-gray-600">Health Experts</div>
            </div>
            <div>
              <div className="text-3xl font-bold text-gray-900 mb-2">24/7</div>
              <div className="text-gray-600">AI Support</div>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12 px-6">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center space-x-2 mb-4 md:mb-0">
              <Heart className="h-6 w-6" />
              <span className="text-xl font-bold">CuraLink</span>
            </div>
            <div className="text-center md:text-right">
              <p className="text-gray-400">Empowering medical breakthroughs through connection</p>
              <p className="text-sm text-gray-500 mt-2">© 2024 CuraLink. All rights reserved.</p>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}
