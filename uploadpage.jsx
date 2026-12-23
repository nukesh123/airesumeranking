import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { useDropzone } from 'react-dropzone';
import { 
  Upload, FileText, X, AlertCircle, CheckCircle, 
  Loader2, Sparkles, ArrowRight, Zap
} from 'lucide-react';
import { resumeAPI } from '../services/api';

const UploadPage = () => {
  const navigate = useNavigate();
  const [file, setFile] = useState(null);
  const [resumeText, setResumeText] = useState('');
  const [jobDescription, setJobDescription] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState('');
  const [parseResult, setParseResult] = useState(null);

  const onDrop = useCallback(async (acceptedFiles) => {
    const uploadedFile = acceptedFiles[0];
    if (!uploadedFile) return;

    // Validate file type
    const validTypes = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
    if (!validTypes.includes(uploadedFile.type) && !uploadedFile.name.match(/\.(pdf|docx)$/i)) {
      setError('Please upload a PDF or DOCX file');
      return;
    }

    // Validate file size (5MB max)
    if (uploadedFile.size > 5 * 1024 * 1024) {
      setError('File size must be less than 5MB');
      return;
    }

    setFile(uploadedFile);
    setError('');
    setIsUploading(true);
    setParseResult(null);

    try {
      const formData = new FormData();
      formData.append('file', uploadedFile);

      const response = await resumeAPI.parseResume(formData);
      
      if (response.data.success) {
        setResumeText(response.data.text);
        setParseResult(response.data.structured_data);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to parse resume');
      setFile(null);
    } finally {
      setIsUploading(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    },
    maxFiles: 1
  });

  const removeFile = () => {
    setFile(null);
    setResumeText('');
    setParseResult(null);
    setError('');
  };

  const handleAnalyze = async () => {
    if (!resumeText.trim()) {
      setError('Please upload a resume first');
      return;
    }
    if (!jobDescription.trim()) {
      setError('Please enter a job description');
      return;
    }

    setIsAnalyzing(true);
    setError('');

    try {
      const response = await resumeAPI.analyze({
        resume_text: resumeText,
        job_description: jobDescription
      });

      if (response.data.success) {
        // Store results in sessionStorage for dashboard
        sessionStorage.setItem('analysisResult', JSON.stringify(response.data.analysis));
        sessionStorage.setItem('resumeText', resumeText);
        sessionStorage.setItem('jobDescription', jobDescription);
        navigate('/dashboard');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed. Please try again.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <div className="min-h-screen py-12 px-4">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <h1 className="text-4xl md:text-5xl font-bold mb-4">
            Analyze Your <span className="gradient-text">Resume</span>
          </h1>
          <p className="text-dark-400 text-lg max-w-2xl mx-auto">
            Upload your resume and paste the job description to get a comprehensive 
            ATS analysis with strict, differentiated scoring.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left Column - Resume Upload */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 }}
          >
            <div className="glass rounded-2xl p-6">
              <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <FileText className="w-5 h-5 text-neon-green" />
                Upload Resume
              </h2>

              {/* Dropzone */}
              <AnimatePresence mode="wait">
                {!file ? (
                  <motion.div
                    key="dropzone"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    {...getRootProps()}
                    className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-300 ${
                      isDragActive
                        ? 'border-neon-green bg-neon-green/5'
                        : 'border-dark-600 hover:border-neon-green/50 hover:bg-dark-800/50'
                    }`}
                  >
                    <input {...getInputProps()} />
                    <motion.div
                      animate={isDragActive ? { scale: 1.1 } : { scale: 1 }}
                      className="flex flex-col items-center"
                    >
                      <div className="w-16 h-16 rounded-xl bg-dark-700 flex items-center justify-center mb-4">
                        <Upload className="w-8 h-8 text-neon-green" />
                      </div>
                      <p className="text-white font-medium mb-2">
                        {isDragActive ? 'Drop your resume here' : 'Drag & drop your resume'}
                      </p>
                      <p className="text-dark-400 text-sm">
                        or click to browse (PDF, DOCX)
                      </p>
                    </motion.div>
                  </motion.div>
                ) : (
                  <motion.div
                    key="file"
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    exit={{ opacity: 0, scale: 0.95 }}
                    className="relative rounded-xl bg-dark-800/50 border border-dark-600 p-4"
                  >
                    <div className="flex items-center gap-4">
                      <div className="w-12 h-12 rounded-lg bg-neon-green/10 flex items-center justify-center flex-shrink-0">
                        <FileText className="w-6 h-6 text-neon-green" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-white font-medium truncate">{file.name}</p>
                        <p className="text-dark-400 text-sm">
                          {(file.size / 1024).toFixed(1)} KB
                        </p>
                      </div>
                      <button
                        onClick={removeFile}
                        className="p-2 rounded-lg bg-dark-700 hover:bg-red-500/20 hover:text-red-400 transition-colors"
                      >
                        <X className="w-5 h-5" />
                      </button>
                    </div>

                    {/* Parse Result Preview */}
                    {parseResult && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        className="mt-4 pt-4 border-t border-dark-600"
                      >
                        <div className="grid grid-cols-2 gap-3">
                          <div className="p-3 rounded-lg bg-dark-700/50">
                            <p className="text-dark-400 text-xs mb-1">Word Count</p>
                            <p className="text-white font-medium">{parseResult.word_count}</p>
                          </div>
                          <div className="p-3 rounded-lg bg-dark-700/50">
                            <p className="text-dark-400 text-xs mb-1">Experience</p>
                            <p className="text-white font-medium">{parseResult.experience_years}+ years</p>
                          </div>
                          <div className="p-3 rounded-lg bg-dark-700/50">
                            <p className="text-dark-400 text-xs mb-1">Skills Found</p>
                            <p className="text-white font-medium">{parseResult.skills.length}</p>
                          </div>
                          <div className="p-3 rounded-lg bg-dark-700/50">
                            <p className="text-dark-400 text-xs mb-1">Has Metrics</p>
                            <p className="text-white font-medium">
                              {parseResult.has_metrics ? 'Yes' : 'No'}
                            </p>
                          </div>
                        </div>

                        {parseResult.skills.length > 0 && (
                          <div className="mt-3 flex flex-wrap gap-2">
                            {parseResult.skills.slice(0, 6).map((skill, i) => (
                              <span
                                key={i}
                                className="px-2 py-1 rounded-md bg-neon-green/10 text-neon-green text-xs"
                              >
                                {skill}
                              </span>
                            ))}
                            {parseResult.skills.length > 6 && (
                              <span className="px-2 py-1 rounded-md bg-dark-600 text-dark-300 text-xs">
                                +{parseResult.skills.length - 6} more
                              </span>
                            )}
                          </div>
                        )}
                      </motion.div>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>

              {/* Loading State */}
              {isUploading && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="mt-4 flex items-center gap-3 text-neon-green"
                >
                  <Loader2 className="w-5 h-5 animate-spin" />
                  <span>Parsing resume...</span>
                </motion.div>
              )}

              {/* Manual Text Input */}
              <div className="mt-6">
                <label className="block text-dark-300 text-sm mb-2">
                  Or paste your resume text directly:
                </label>
                <textarea
                  value={resumeText}
                  onChange={(e) => setResumeText(e.target.value)}
                  placeholder="Paste your resume content here..."
                  className="w-full h-40 bg-dark-800 border border-dark-600 rounded-xl px-4 py-3 text-white placeholder-dark-400 focus:outline-none focus:border-neon-green focus:ring-2 focus:ring-neon-green/20 transition-all resize-none font-mono text-sm"
                />
              </div>
            </div>
          </motion.div>

          {/* Right Column - Job Description */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
          >
            <div className="glass rounded-2xl p-6">
              <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
                <Zap className="w-5 h-5 text-neon-blue" />
                Job Description
              </h2>

              <textarea
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the job description you're applying for...

Example:
Senior Software Engineer

We are looking for an experienced software engineer to join our team...

Requirements:
- 5+ years of experience with Python
- Experience with cloud platforms (AWS/GCP)
- Strong problem-solving skills
..."
                className="w-full h-80 bg-dark-800 border border-dark-600 rounded-xl px-4 py-3 text-white placeholder-dark-400 focus:outline-none focus:border-neon-green focus:ring-2 focus:ring-neon-green/20 transition-all resize-none font-mono text-sm"
              />

              {/* Character Count */}
              <div className="mt-2 flex justify-between items-center text-sm">
                <span className="text-dark-400">
                  {jobDescription.length} characters
                </span>
                <span className="text-dark-500">
                  Tip: Include full requirements section
                </span>
              </div>

              {/* Quick Tips */}
              <div className="mt-6 p-4 rounded-xl bg-dark-800/50 border border-dark-700">
                <h3 className="text-white font-medium mb-3 flex items-center gap-2">
                  <Sparkles className="w-4 h-4 text-yellow-500" />
                  Tips for Better Analysis
                </h3>
                <ul className="space-y-2 text-dark-400 text-sm">
                  <li className="flex items-start gap-2">
                    <CheckCircle className="w-4 h-4 text-neon-green mt-0.5 flex-shrink-0" />
                    Include the complete job requirements section
                  </li>
                  <li className="flex items-start gap-2">
                    <CheckCircle className="w-4 h-4 text-neon-green mt-0.5 flex-shrink-0" />
                    Add skills and qualifications listed
                  </li>
                  <li className="flex items-start gap-2">
                    <CheckCircle className="w-4 h-4 text-neon-green mt-0.5 flex-shrink-0" />
                    Include responsibilities and expectations
                  </li>
                </ul>
              </div>
            </div>
          </motion.div>
        </div>

        {/* Error Message */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 10 }}
              className="mt-6 p-4 rounded-xl bg-red-500/10 border border-red-500/30 flex items-center gap-3 text-red-400"
            >
              <AlertCircle className="w-5 h-5 flex-shrink-0" />
              <span>{error}</span>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Analyze Button */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="mt-8 flex justify-center"
        >
          <motion.button
            onClick={handleAnalyze}
            disabled={isAnalyzing || !resumeText.trim() || !jobDescription.trim()}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="flex items-center gap-3 bg-gradient-to-r from-neon-green to-emerald-500 text-dark-950 font-semibold px-10 py-4 rounded-xl text-lg disabled:opacity-50 disabled:cursor-not-allowed neon-glow"
          >
            {isAnalyzing ? (
              <>
                <Loader2 className="w-6 h-6 animate-spin" />
                Analyzing Resume...
              </>
            ) : (
              <>
                <Sparkles className="w-6 h-6" />
                Analyze Resume
                <ArrowRight className="w-6 h-6" />
              </>
            )}
          </motion.button>
        </motion.div>

        {/* Processing Animation */}
        <AnimatePresence>
          {isAnalyzing && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-dark-950/80 backdrop-blur-sm z-50 flex items-center justify-center"
            >
              <div className="text-center">
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                  className="w-24 h-24 rounded-full border-4 border-dark-700 border-t-neon-green mx-auto mb-6"
                />
                <h3 className="text-2xl font-bold mb-2">AI Analysis in Progress</h3>
                <p className="text-dark-400">
                  Processing your resume with our advanced ATS engine...
                </p>
                <div className="mt-6 space-y-2">
                  {['Extracting keywords', 'Matching skills', 'Analyzing structure', 'Calculating score'].map((step, i) => (
                    <motion.p
                      key={step}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: i * 0.5 }}
                      className="text-neon-green text-sm"
                    >
                      ✓ {step}
                    </motion.p>
                  ))}
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};

export default UploadPage;