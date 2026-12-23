import React from 'react';
import { BarChart3, Brain, Target, MessageSquare, ArrowRight, PlayCircle, ShieldCheck } from 'lucide-react';

const Homepage = () => {
  return (
    <div className="min-h-screen bg-[#020617] text-slate-100 font-sans">
      
      {/* Navigation Bar */}
      <nav className="flex items-center justify-between px-8 py-6 max-w-7xl mx-auto">
        <div className="flex items-center gap-2 font-bold text-2xl tracking-tighter text-white">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">R</div>
          Resume<span className="text-blue-500">AI</span>
        </div>
        <div className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-400">
          <a href="#" className="hover:text-white transition-colors">Home</a>
          <a href="#" className="hover:text-white transition-colors">Analyze</a>
          <a href="#" className="hover:text-white transition-colors">Dashboard</a>
        </div>
        <button className="bg-blue-600 hover:bg-blue-500 text-white px-5 py-2 rounded-full text-sm font-semibold transition-all">
          Get Started
        </button>
      </nav>

      {/* Hero Section */}
      <main className="max-w-7xl mx-auto px-8 pt-16 pb-24">
        <div className="grid lg:grid-cols-2 gap-16 items-center">
          
          {/* Left Content */}
          <div className="space-y-8">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-bold uppercase tracking-widest">
              ✨ AI-Powered Resume Intelligence
            </div>
            
            <h1 className="text-6xl md:text-7xl font-extrabold text-white leading-[1.1] tracking-tight">
              Optimize Your <span className="text-blue-500">Resume.</span><br/>
              <span className="bg-gradient-to-r from-emerald-400 to-cyan-400 bg-clip-text text-transparent">
                Maximize Career.
              </span>
            </h1>

            <p className="text-xl text-slate-400 leading-relaxed max-w-xl">
              Advanced AI analysis that thinks like a recruiter. Get strict, accurate ATS scores and actionable insights to land your dream job.
            </p>

            <div className="flex flex-wrap gap-4">
              <button className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-4 rounded-xl font-bold flex items-center gap-2 transition-all shadow-lg shadow-blue-900/20 active:scale-95">
                Analyze Your Resume <ArrowRight className="w-5 h-5" />
              </button>
              <button className="bg-slate-900 hover:bg-slate-800 border border-slate-800 text-white px-8 py-4 rounded-xl font-bold flex items-center gap-2 transition-all active:scale-95">
                <PlayCircle className="w-5 h-5 text-blue-500" /> View Demo
              </button>
            </div>

            {/* Simple Stats Row */}
            <div className="grid grid-cols-3 gap-8 pt-8 border-t border-slate-900">
              <div><p className="text-2xl font-bold text-white">50K+</p><p className="text-xs text-slate-500 uppercase font-bold">Analyzed</p></div>
              <div><p className="text-2xl font-bold text-white">95%</p><p className="text-xs text-slate-500 uppercase font-bold">Accuracy</p></div>
              <div><p className="text-2xl font-bold text-white">10K+</p><p className="text-xs text-slate-500 uppercase font-bold">Users</p></div>
            </div>
          </div>

          {/* Right Visual Element (Mockup) */}
          <div className="relative group">
            <div className="absolute -inset-1 bg-gradient-to-r from-blue-600 to-emerald-600 rounded-2xl blur opacity-25 group-hover:opacity-40 transition duration-1000"></div>
            <div className="relative bg-slate-900 border border-slate-800 rounded-2xl p-4 shadow-2xl">
              <div className="bg-slate-950 rounded-xl p-6 border border-slate-800/50">
                <div className="flex items-center justify-between mb-8">
                  <div className="h-4 w-32 bg-slate-800 rounded-full"></div>
                  <div className="h-8 w-8 bg-blue-500/20 rounded-lg"></div>
                </div>
                <div className="space-y-4">
                  <div className="h-3 w-full bg-slate-800 rounded-full"></div>
                  <div className="h-3 w-5/6 bg-slate-800 rounded-full"></div>
                  <div className="h-3 w-4/6 bg-slate-800 rounded-full"></div>
                </div>
                <div className="mt-12 flex justify-center">
                   <div className="w-32 h-32 rounded-full border-8 border-blue-500/20 border-t-blue-500 flex items-center justify-center font-bold text-2xl">
                     85%
                   </div>
                </div>
                <p className="text-center mt-4 text-sm text-slate-400 font-medium">ATS Match Score</p>
              </div>
            </div>
          </div>
        </div>
      </main>

      {/* Features Grid Section */}
      <section className="bg-slate-900/30 py-24 border-t border-slate-900">
        <div className="max-w-7xl mx-auto px-8">
          <div className="text-center mb-16 space-y-4">
            <h2 className="text-4xl font-bold text-white">Built for <span className="text-blue-500">Winners</span></h2>
            <p className="text-slate-400 max-w-xl mx-auto text-lg">Unique features designed to bypass recruiter filters and human bias.</p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            <FeatureCard icon={<BarChart3/>} title="ATS Analysis" desc="Differentiated scores with strict recruiter-level evaluation." color="blue"/>
            <FeatureCard icon={<Brain/>} title="Brain Simulation" desc="See what recruiters see in the first 6 seconds." color="emerald"/>
            <FeatureCard icon={<Target/>} title="Job Probability" desc="Exact chances of getting shortlisted for any role." color="purple"/>
            <FeatureCard icon={<MessageSquare/>} title="Mock Interviews" desc="Personalized questions based on your resume." color="cyan"/>
          </div>
        </div>
      </section>
    </div>
  );
};

const FeatureCard = ({ icon, title, desc, color }) => (
  <div className="bg-slate-900 border border-slate-800 p-8 rounded-3xl hover:border-blue-500/50 transition-all group">
    <div className={`w-12 h-12 rounded-2xl bg-slate-950 flex items-center justify-center mb-6 text-blue-500 group-hover:scale-110 transition-transform`}>
      {icon}
    </div>
    <h3 className="text-xl font-bold text-white mb-3">{title}</h3>
    <p className="text-slate-400 text-sm leading-relaxed">{desc}</p>
  </div>
);

export default Homepage;