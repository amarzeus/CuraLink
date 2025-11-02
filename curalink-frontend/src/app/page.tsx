import Link from 'next/link'
import { ArrowRight, Users, Microscope, Heart, Activity, BookOpen, MessageCircle, Zap } from 'lucide-react'

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-teal-50">
      {/* Navigation */}
      <nav className="flex justify-between items-center px-6 py-6 bg-white/70 backdrop-blur-md border-b border-gray-100">
        <div className="flex items-center space-x-3">
          <div className="relative">
            <Heart className="h-9 w-9 text-primary-600" />
            <div className="absolute -top-1 -right-1 h-3 w-3 bg-accent-500 rounded-full animate-pulse"></div>
          </div>
          <span className="text-2xl font-bold bg-gradient-to-r from-gray-900 to-gray-700 bg-clip-text text-transparent">CuraLink</span>
        </div>
        <div className="flex items-center space-x-6">
          <Link href="/login" className="text-gray-600 hover:text-primary-600 transition-all duration-200 font-medium">
            Sign In
          </Link>
          <Link href="/signup" className="bg-primary-600 hover:bg-primary-700 text-white font-semibold py-3 px-6 rounded-xl transition-all duration-200 shadow-md hover:shadow-lg hover:scale-105">
            Get Started
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="max-w-7xl mx-auto px-6 py-20">
        <div className="text-center mb-20">
          <div className="inline-flex items-center px-4 py-2 bg-primary-100 text-primary-700 rounded-full text-sm font-medium mb-6">
            <Zap className="h-4 w-4 mr-2" />
            AI-Powered Medical Innovation Platform
          </div>
          
          <h1 className="text-6xl font-bold text-gray-900 mb-8 leading-tight tracking-tight">
            Where Patients Meet
            <span className="block text-transparent bg-clip-text bg-gradient-to-r from-primary-600 to-secondary-600">Medical Breakthroughs</span>
          </h1>
          
          <p className="text-xl text-gray-600 mb-12 max-w-4xl mx-auto leading-relaxed">
            Connect with cutting-edge clinical trials, discover groundbreaking research, and collaborate with world-class health experts—all powered by intelligent AI that understands your unique medical journey.
          </p>
          
          {/* User Type Selection */}
          <div className="flex flex-col sm:flex-row gap-6 justify-center items-center mb-16">
            <Link 
              href="/signup/patient" 
              className="group bg-white hover:bg-gray-50 border-2 border-primary-200 text-primary-700 font-semibold py-5 px-10 rounded-2xl transition-all duration-300 shadow-lg hover:shadow-xl hover:scale-105 flex items-center space-x-4"
            >
              <div className="bg-primary-100 p-3 rounded-xl group-hover:bg-primary-200 transition-colors">
                <Users className="h-7 w-7" />
              </div>
              <div className="text-left">
                <div className="font-semibold">I'm a Patient or Caregiver</div>
                <div className="text-sm text-gray-500">Find trials & experts</div>
              </div>
              <ArrowRight className="h-6 w-6 group-hover:translate-x-2 transition-transform" />
            </Link>
            
            <Link 
              href="/signup/researcher" 
              className="group bg-gradient-to-r from-primary-600 to-primary-700 hover:from-primary-700 hover:to-primary-800 text-white font-semibold py-5 px-10 rounded-2xl transition-all duration-300 shadow-lg hover:shadow-xl hover:scale-105 flex items-center space-x-4"
            >
              <div className="bg-white/20 p-3 rounded-xl group-hover:bg-white/30 transition-colors">
                <Microscope className="h-7 w-7" />
              </div>
              <div className="text-left">
                <div className="font-semibold">I'm a Researcher</div>
                <div className="text-sm text-primary-100">Share & collaborate</div>
              </div>
              <ArrowRight className="h-6 w-6 group-hover:translate-x-2 transition-transform" />
            </Link>
          </div>
        </div>

        {/* Features Grid */}
        <div className="grid md:grid-cols-3 gap-8 mb-20">
          <div className="group bg-white rounded-2xl shadow-sm border border-gray-100 p-8 hover:shadow-xl transition-all duration-300 hover:scale-105">
            <div className="w-14 h-14 bg-gradient-to-br from-primary-100 to-primary-200 rounded-xl flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform">
              <Users className="h-8 w-8 text-primary-600" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-4">For Patients</h3>
            <p className="text-gray-600 leading-relaxed">
              Find clinical trials tailored to your condition, connect with health experts, and access the latest medical research in simple, understandable language.
            </p>
            <div className="mt-6 flex flex-wrap gap-2 justify-center">
              <span className="px-3 py-1 bg-primary-50 text-primary-700 rounded-full text-xs font-medium">Personalized Matches</span>
              <span className="px-3 py-1 bg-primary-50 text-primary-700 rounded-full text-xs font-medium">Expert Access</span>
            </div>
          </div>

          <div className="group bg-white rounded-2xl shadow-sm border border-gray-100 p-8 hover:shadow-xl transition-all duration-300 hover:scale-105">
            <div className="w-14 h-14 bg-gradient-to-br from-secondary-100 to-secondary-200 rounded-xl flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform">
              <Microscope className="h-8 w-8 text-secondary-600" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-4">For Researchers</h3>
            <p className="text-gray-600 leading-relaxed">
              Discover collaborators, manage clinical trials, share publications, and engage with patients to advance medical research together.
            </p>
            <div className="mt-6 flex flex-wrap gap-2 justify-center">
              <span className="px-3 py-1 bg-secondary-50 text-secondary-700 rounded-full text-xs font-medium">Collaboration Tools</span>
              <span className="px-3 py-1 bg-secondary-50 text-secondary-700 rounded-full text-xs font-medium">Trial Management</span>
            </div>
          </div>

          <div className="group bg-white rounded-2xl shadow-sm border border-gray-100 p-8 hover:shadow-xl transition-all duration-300 hover:scale-105">
            <div className="w-14 h-14 bg-gradient-to-br from-accent-100 to-accent-200 rounded-xl flex items-center justify-center mx-auto mb-6 group-hover:scale-110 transition-transform">
              <Zap className="h-8 w-8 text-accent-600" />
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-4">AI-Powered</h3>
            <p className="text-gray-600 leading-relaxed">
              Our intelligent system provides personalized recommendations, summarizes complex medical content, and connects the right people at the right time.
            </p>
            <div className="mt-6 flex flex-wrap gap-2 justify-center">
              <span className="px-3 py-1 bg-accent-50 text-accent-700 rounded-full text-xs font-medium">Smart Matching</span>
              <span className="px-3 py-1 bg-accent-50 text-accent-700 rounded-full text-xs font-medium">24/7 Support</span>
            </div>
          </div>
        </div>

        {/* How It Works */}
        <div className="mb-20">
          <div className="text-center mb-12">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">How CuraLink Works</h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Get started in minutes and connect with the medical community
            </p>
          </div>
          
          <div className="grid md:grid-cols-4 gap-6">
            <div className="text-center">
              <div className="w-12 h-12 bg-primary-600 text-white rounded-full flex items-center justify-center mx-auto mb-4 font-bold text-lg">1</div>
              <h4 className="font-semibold text-gray-900 mb-2">Sign Up</h4>
              <p className="text-sm text-gray-600">Create your profile as patient or researcher</p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-primary-600 text-white rounded-full flex items-center justify-center mx-auto mb-4 font-bold text-lg">2</div>
              <h4 className="font-semibold text-gray-900 mb-2">Get Matched</h4>
              <p className="text-sm text-gray-600">AI finds relevant trials, experts, or collaborators</p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-primary-600 text-white rounded-full flex items-center justify-center mx-auto mb-4 font-bold text-lg">3</div>
              <h4 className="font-semibold text-gray-900 mb-2">Connect</h4>
              <p className="text-sm text-gray-600">Reach out and start meaningful conversations</p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-primary-600 text-white rounded-full flex items-center justify-center mx-auto mb-4 font-bold text-lg">4</div>
              <h4 className="font-semibold text-gray-900 mb-2">Collaborate</h4>
              <p className="text-sm text-gray-600">Work together to advance medical breakthroughs</p>
            </div>
          </div>
        </div>

        {/* Stats Section */}
        <div className="bg-gradient-to-r from-primary-600 to-secondary-600 rounded-3xl shadow-xl p-12 text-white mb-20">
          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold mb-2">Join a Growing Medical Community</h2>
            <p className="text-primary-100">Trusted by patients and researchers worldwide</p>
          </div>
          <div className="grid md:grid-cols-4 gap-8 text-center">
            <div>
              <div className="text-4xl font-bold mb-2">10,000+</div>
              <div className="text-primary-100">Clinical Trials</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2">50,000+</div>
              <div className="text-primary-100">Research Papers</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2">5,000+</div>
              <div className="text-primary-100">Health Experts</div>
            </div>
            <div>
              <div className="text-4xl font-bold mb-2">24/7</div>
              <div className="text-primary-100">AI Support</div>
            </div>
          </div>
        </div>

        {/* CTA Section */}
        <div className="text-center bg-gray-50 rounded-3xl p-12">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Ready to Transform Your Medical Journey?
          </h2>
          <p className="text-lg text-gray-600 mb-8 max-w-2xl mx-auto">
            Join thousands of patients and researchers already using CuraLink to accelerate medical breakthroughs.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link 
              href="/signup" 
              className="bg-primary-600 hover:bg-primary-700 text-white font-semibold py-4 px-8 rounded-xl transition-all duration-200 shadow-lg hover:shadow-xl hover:scale-105"
            >
              Get Started Free
            </Link>
            <Link 
              href="#" 
              className="bg-white hover:bg-gray-50 text-gray-700 font-semibold py-4 px-8 rounded-xl transition-all duration-200 shadow-md hover:shadow-lg border border-gray-200"
            >
              Learn More
            </Link>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-16 px-6">
        <div className="max-w-7xl mx-auto">
          <div className="grid md:grid-cols-4 gap-8 mb-12">
            <div>
              <div className="flex items-center space-x-2 mb-4">
                <Heart className="h-6 w-6 text-primary-400" />
                <span className="text-xl font-bold">CuraLink</span>
              </div>
              <p className="text-gray-400 text-sm leading-relaxed">
                Empowering medical breakthroughs through intelligent connections between patients and researchers.
              </p>
            </div>
            
            <div>
              <h4 className="font-semibold mb-4">For Patients</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><Link href="#" className="hover:text-white transition-colors">Find Clinical Trials</Link></li>
                <li><Link href="#" className="hover:text-white transition-colors">Connect with Experts</Link></li>
                <li><Link href="#" className="hover:text-white transition-colors">Research Library</Link></li>
                <li><Link href="#" className="hover:text-white transition-colors">Community Forums</Link></li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-semibold mb-4">For Researchers</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><Link href="#" className="hover:text-white transition-colors">Find Collaborators</Link></li>
                <li><Link href="#" className="hover:text-white transition-colors">Manage Trials</Link></li>
                <li><Link href="#" className="hover:text-white transition-colors">Share Publications</Link></li>
                <li><Link href="#" className="hover:text-white transition-colors">Engage Patients</Link></li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-semibold mb-4">Company</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><Link href="#" className="hover:text-white transition-colors">About Us</Link></li>
                <li><Link href="#" className="hover:text-white transition-colors">Contact</Link></li>
                <li><Link href="#" className="hover:text-white transition-colors">Privacy Policy</Link></li>
                <li><Link href="#" className="hover:text-white transition-colors">Terms of Service</Link></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-gray-800 pt-8 flex flex-col md:flex-row justify-between items-center">
            <p className="text-gray-400 text-sm mb-4 md:mb-0">
              © 2024 CuraLink. All rights reserved.
            </p>
            <div className="flex space-x-6">
              <Link href="#" className="text-gray-400 hover:text-white transition-colors">
                <BookOpen className="h-5 w-5" />
              </Link>
              <Link href="#" className="text-gray-400 hover:text-white transition-colors">
                <MessageCircle className="h-5 w-5" />
              </Link>
              <Link href="#" className="text-gray-400 hover:text-white transition-colors">
                <Activity className="h-5 w-5" />
              </Link>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}
