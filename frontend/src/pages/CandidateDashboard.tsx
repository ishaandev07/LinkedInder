import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  ChevronLeft, 
  ChevronRight, 
  Heart, 
  X, 
  Briefcase,
  MapPin,
  DollarSign,
  Clock,
  Building,
  Star,
  Loader2,
  RefreshCw,
  Upload
} from 'lucide-react';
import { api } from '../utils/api';
import { cn } from '../utils/constants';

interface Job {
  id: number;
  title: string;
  company: string;
  location: string;
  salary_min?: number;
  salary_max?: number;
  job_type: string;
  seniority_level: string;
  required_skills: string[];
  description: string;
  created_at: string;
  match_score?: number;
}

export function CandidateDashboard() {
  const navigate = useNavigate();
  
  const [jobs, setJobs] = useState<Job[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [isActioning, setIsActioning] = useState(false);
  const [hasProfile, setHasProfile] = useState(false);
  const [swipeDirection, setSwipeDirection] = useState<'left' | 'right' | null>(null);

  const fetchJobs = useCallback(async () => {
    try {
      setIsLoading(true);
      const response = await api.get('/candidates/jobs');
      setJobs(response.data.jobs || []);
      setCurrentIndex(0);
    } catch (err) {
      console.error('Failed to fetch jobs:', err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const checkProfile = useCallback(async () => {
    try {
      const response = await api.get('/candidates/profile');
      setHasProfile(!!response.data);
    } catch {
      setHasProfile(false);
    }
  }, []);

  useEffect(() => {
    checkProfile();
    fetchJobs();
  }, [checkProfile, fetchJobs]);

  const currentJob = jobs[currentIndex];

  const handleSwipe = async (direction: 'like' | 'pass') => {
    if (!currentJob || isActioning) return;
    
    setIsActioning(true);
    setSwipeDirection(direction === 'like' ? 'right' : 'left');
    
    try {
      await api.post(`/candidates/jobs/${currentJob.id}/${direction}`);
      
      setTimeout(() => {
        setSwipeDirection(null);
        if (currentIndex < jobs.length - 1) {
          setCurrentIndex(prev => prev + 1);
        } else {
          fetchJobs();
        }
        setIsActioning(false);
      }, 300);
    } catch (err) {
      console.error('Failed to swipe:', err);
      setSwipeDirection(null);
      setIsActioning(false);
    }
  };

  const formatSalary = (min?: number, max?: number) => {
    if (!min && !max) return 'Not specified';
    const format = (n: number) => `$${(n / 1000).toFixed(0)}k`;
    if (min && max) return `${format(min)} - ${format(max)}`;
    if (min) return `From ${format(min)}`;
    return `Up to ${format(max!)}`;
  };

  if (!hasProfile) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="bg-white rounded-2xl shadow-xl p-8 max-w-md text-center">
          <div className="w-16 h-16 bg-indigo-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Upload className="w-8 h-8 text-indigo-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Upload Your CV</h2>
          <p className="text-gray-600 mb-6">
            To start matching with jobs, please upload your CV first.
          </p>
          <button
            onClick={() => navigate('/candidate/profile')}
            className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-6 py-3 rounded-lg font-medium hover:from-indigo-700 hover:to-purple-700 transition-all"
          >
            Complete Profile
          </button>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-12 h-12 text-indigo-600 animate-spin mx-auto mb-4" />
          <p className="text-gray-600">Finding jobs for you...</p>
        </div>
      </div>
    );
  }

  if (jobs.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="bg-white rounded-2xl shadow-xl p-8 max-w-md text-center">
          <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Briefcase className="w-8 h-8 text-gray-400" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">No More Jobs</h2>
          <p className="text-gray-600 mb-6">
            You've seen all available jobs. Check back later for new opportunities!
          </p>
          <button
            onClick={fetchJobs}
            className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-6 py-3 rounded-lg font-medium hover:from-indigo-700 hover:to-purple-700 transition-all inline-flex items-center gap-2"
          >
            <RefreshCw className="w-5 h-5" />
            Refresh Jobs
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 pt-20 pb-8">
      <div className="max-w-lg mx-auto px-4">
        {/* Progress */}
        <div className="mb-6 text-center">
          <p className="text-sm text-gray-500">
            {currentIndex + 1} of {jobs.length} jobs
          </p>
          <div className="w-full bg-gray-200 rounded-full h-1.5 mt-2">
            <div 
              className="bg-indigo-600 h-1.5 rounded-full transition-all"
              style={{ width: `${((currentIndex + 1) / jobs.length) * 100}%` }}
            />
          </div>
        </div>

        {/* Job Card */}
        <div 
          className={cn(
            "bg-white rounded-3xl shadow-xl overflow-hidden transition-all duration-300",
            swipeDirection === 'left' && "-translate-x-full opacity-0 rotate-12",
            swipeDirection === 'right' && "translate-x-full opacity-0 -rotate-12"
          )}
        >
          {/* Header with match score */}
          <div className="bg-gradient-to-r from-indigo-600 to-purple-600 p-6 text-white">
            <div className="flex items-start justify-between">
              <div>
                <h2 className="text-2xl font-bold">{currentJob.title}</h2>
                <div className="flex items-center gap-2 mt-1 text-indigo-100">
                  <Building className="w-4 h-4" />
                  <span>{currentJob.company}</span>
                </div>
              </div>
              {currentJob.match_score && (
                <div className="bg-white/20 backdrop-blur-sm rounded-xl px-3 py-2 text-center">
                  <div className="flex items-center gap-1">
                    <Star className="w-4 h-4 fill-yellow-300 text-yellow-300" />
                    <span className="font-bold">{currentJob.match_score}%</span>
                  </div>
                  <p className="text-xs text-indigo-100">Match</p>
                </div>
              )}
            </div>
          </div>

          {/* Job Details */}
          <div className="p-6 space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="flex items-center gap-2 text-gray-600">
                <MapPin className="w-5 h-5 text-gray-400" />
                <span>{currentJob.location}</span>
              </div>
              <div className="flex items-center gap-2 text-gray-600">
                <DollarSign className="w-5 h-5 text-gray-400" />
                <span>{formatSalary(currentJob.salary_min, currentJob.salary_max)}</span>
              </div>
              <div className="flex items-center gap-2 text-gray-600">
                <Clock className="w-5 h-5 text-gray-400" />
                <span className="capitalize">{currentJob.job_type.replace('_', ' ')}</span>
              </div>
              <div className="flex items-center gap-2 text-gray-600">
                <Briefcase className="w-5 h-5 text-gray-400" />
                <span className="capitalize">{currentJob.seniority_level}</span>
              </div>
            </div>

            {/* Description */}
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">About the role</h3>
              <p className="text-gray-600 text-sm line-clamp-4">
                {currentJob.description}
              </p>
            </div>

            {/* Skills */}
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Required Skills</h3>
              <div className="flex flex-wrap gap-2">
                {currentJob.required_skills.slice(0, 6).map((skill, idx) => (
                  <span 
                    key={idx}
                    className="bg-indigo-50 text-indigo-700 px-3 py-1 rounded-full text-sm font-medium"
                  >
                    {skill}
                  </span>
                ))}
                {currentJob.required_skills.length > 6 && (
                  <span className="bg-gray-100 text-gray-600 px-3 py-1 rounded-full text-sm">
                    +{currentJob.required_skills.length - 6} more
                  </span>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center justify-center gap-6 mt-8">
          <button
            onClick={() => handleSwipe('pass')}
            disabled={isActioning}
            className="w-16 h-16 bg-white rounded-full shadow-lg flex items-center justify-center text-red-500 hover:bg-red-50 hover:scale-110 transition-all disabled:opacity-50"
          >
            <X className="w-8 h-8" />
          </button>
          
          <button
            onClick={() => setCurrentIndex(prev => Math.max(0, prev - 1))}
            disabled={currentIndex === 0 || isActioning}
            className="w-12 h-12 bg-white rounded-full shadow-lg flex items-center justify-center text-gray-400 hover:bg-gray-50 transition-all disabled:opacity-50"
          >
            <ChevronLeft className="w-6 h-6" />
          </button>
          
          <button
            onClick={() => setCurrentIndex(prev => Math.min(jobs.length - 1, prev + 1))}
            disabled={currentIndex === jobs.length - 1 || isActioning}
            className="w-12 h-12 bg-white rounded-full shadow-lg flex items-center justify-center text-gray-400 hover:bg-gray-50 transition-all disabled:opacity-50"
          >
            <ChevronRight className="w-6 h-6" />
          </button>
          
          <button
            onClick={() => handleSwipe('like')}
            disabled={isActioning}
            className="w-16 h-16 bg-gradient-to-r from-green-400 to-emerald-500 rounded-full shadow-lg flex items-center justify-center text-white hover:scale-110 transition-all disabled:opacity-50"
          >
            <Heart className="w-8 h-8" />
          </button>
        </div>

        {/* Keyboard hint */}
        <p className="text-center text-gray-400 text-sm mt-4">
          Press ← to pass, → to like
        </p>
      </div>
    </div>
  );
}
