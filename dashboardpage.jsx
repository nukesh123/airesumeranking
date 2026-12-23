import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Link } from 'react-router-dom';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar,
  PieChart, Pie, Cell
} from 'recharts';
import {
  ArrowLeft, Download, Share2, RefreshCw, ChevronRight,
  Target, TrendingUp, AlertTriangle, CheckCircle, XCircle,
  Lightbulb, Brain, MessageSquare, Zap, Award, Star, BarChart3
} from 'lucide-react';
import { resumeAPI } from '../services/api';

const DashboardPage = () => {
  const [analysisResult, setAnalysisResult] = useState(null);
  const [resumeText, setResumeText] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [activeTab, setActiveTab] = useState('overview');
  const [additionalData, setAdditionalData] = useState({});
  const [loadingAdditional, setLoadingAdditional] = useState(false);

  useEffect(() => {
    // Load analysis result from sessionStorage
    const stored = sessionStorage.getItem('analysisResult');
    const storedResume = sessionStorage.getItem('resumeText');
    const storedJob = sessionStorage.getItem('jobDescription');

    if (stored) {
      setAnalysisResult(JSON.parse(stored));
      setResumeText(storedResume || '');
      setJobDescription(storedJob || '');
    }

    loadAdditionalData();
  }, []);

  const loadAdditionalData = async () => {
    const storedResume = sessionStorage.getItem('resumeText');
    const storedJob = sessionStorage.getItem('jobDescription');
    
    if (!storedResume || !storedJob) return;

    setLoadingAdditional(true);
    try {
      const [recruiterSim, jobMatch, dna, heatmap, keywords] = await Promise.all([
        resumeAPI.recruiterSimulation({ resume_text: storedResume, job_description: storedJob }),
        resumeAPI.jobMatchProbability({ resume_text: storedResume, job_description: storedJob }),
        resumeAPI.analyzeResumeDNA({ resume_text: storedResume, job_description: storedJob }),
        resumeAPI.generateHeatmap({ resume_text: storedResume, job_description: storedJob }),
        resumeAPI.suggestKeywords({ resume_text: storedResume, job_description: storedJob })
      ]);

      setAdditionalData({
        recruiterSimulation: recruiterSim.data.simulation,
        jobMatchProbability: jobMatch.data.probability,
        resumeDNA: dna.data.dna,
        heatmap: heatmap.data.heatmap,
        suggestedKeywords: keywords.data
      });
    } catch (err) {
      console.error('Failed to load additional data:', err);
    } finally {
      setLoadingAdditional(false);
    }
  };

  if (!analysisResult) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold mb-4">No Analysis Found</h2>
          <p className="text-dark-400 mb-6">Please upload and analyze a resume first.</p>
          <Link to="/upload">
            <motion.button
              whileHover={{ scale: 1.05 }}
              className="flex items-center gap-2 bg-gradient-to-r from-neon-green to-emerald-500 text-dark-950 font-semibold px-6 py-3 rounded-xl mx-auto"
            >
              <ArrowLeft className="w-5 h-5" />
              Go to Upload
            </motion.button>
          </Link>
        </div>
      </div>
    );
  }

  const { ats_score, verdict, breakdown, missing_keywords, weak_areas, suggestions, strengths } = analysisResult;

  // Prepare chart data
  const breakdownChartData = Object.entries(breakdown || {}).map(([key, value]) => ({
    name: key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
    score: value,
    fill: value >= 70 ? '#10B981' : value >= 50 ? '#F59E0B' : '#EF4444'
  }));

  const radarData = Object.entries(breakdown || {}).map(([key, value]) => ({
    subject: key.replace(/_/g, ' ').split(' ').slice(0, 2).join(' '),
    value: value,
    fullMark: 100
  }));
  const tabs = [
    { id: 'overview', label: 'Overview', icon: BarChart3 },
    { id: 'recruiter', label: 'Recruiter View', icon: Users },
  ];

  return (
    // Mee JSX code (UI) ikkada undali
    <div>
       {/* ... existing code ... */}
    </div>
  );
}; // <--- Ee closing brace kachithanga undali!

export default DashboardPage;