import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ChevronLeft,
  ChevronRight,
  Check,
  X,
  User,
  MapPin,
  Briefcase,
  GraduationCap,
  Star,
  RefreshCw,
  Plus,
  Mail,
  Phone,
  Loader2
} from 'lucide-react';
import { api } from '../utils/api';
import { cn } from '../utils/constants';

interface Candidate {
  id: number;
  name: string;
  email: string;
  phone?: string;
  location?: string;
  years_experience: number;
  current_title?: string;
  skills: string[];
  education?: string;
  summary?: string;
  match_score?: number;
  hard_skills_score?: number;
  soft_skills_score?: number;
  experience_score?: number;
  prestige_score?: number;
  seniority_score?: number;
}

interface Job {
  id: number;
  title: string;
  company: string;
}

export function RecruiterDashboard() {
  const navigate = useNavigate();

  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedJobId, setSelectedJobId] = useState<number | null>(null);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [isActioning, setIsActioning] = useState(false);
  const [swipeDirection, setSwipeDirection] = useState<'left' | 'right' | null>(null);

  const fetchJobs = useCallback(async () => {
    try {
      const response = await api.get('/jobs/my-jobs');
      setJobs(response.data.jobs || []);
      if ((response.data.jobs || []).length > 0 && !selectedJobId) {
        setSelectedJobId(response.data.jobs[0].id);
      }
    } catch (err) {
      console.error('Failed to fetch jobs:', err);
    }
  }, [selectedJobId]);

  const fetchCandidates = useCallback(async (jobId: number) => {
    try {
      setIsLoading(true);
      const response = await api.get(`/jobs/${jobId}/ranked-candidates`);
      setCandidates(response.data.candidates || []);
      setCurrentIndex(0);
    } catch (err) {
      console.error('Failed to fetch candidates:', err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  useEffect(() => {
    if (selectedJobId) {
      fetchCandidates(selectedJobId);
    }
  }, [selectedJobId, fetchCandidates]);

  const currentCandidate = candidates[currentIndex];

  const handleSwipe = async (action: 'shortlist' | 'reject') => {
    if (!currentCandidate || !selectedJobId || isActioning) return;

    setIsActioning(true);
    setSwipeDirection(action === 'shortlist' ? 'right' : 'left');

    try {
      await api.post(`/jobs/${selectedJobId}/candidates/${currentCandidate.id}/${action}`);

      setTimeout(() => {
        setSwipeDirection(null);
        if (currentIndex < candidates.length - 1) {
          setCurrentIndex(prev => prev + 1);
        } else {
          fetchCandidates(selectedJobId);
        }
        setIsActioning(false);
      }, 300);
    } catch (err) {
      console.error('Failed to swipe:', err);
      setSwipeDirection(null);
      setIsActioning(false);
    }
  };

  // Defensive array checks
  const safeJobs = Array.isArray(jobs) ? jobs : [];
  const safeCandidates = Array.isArray(candidates) ? candidates : [];
  const safeCurrentCandidate = safeCandidates[currentIndex] || null;

  if (safeJobs.length === 0 && !isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
        <div className="bg-white rounded-2xl shadow-xl p-8 max-w-md text-center">
          <div className="w-16 h-16 bg-indigo-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <Briefcase className="w-8 h-8 text-indigo-600" />
          </div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Post Your First Job</h2>
          <p className="text-gray-600 mb-6">
            Create a job posting to start finding the best candidates.
          </p>
          <button
            onClick={() => navigate('/recruiter/jobs/new')}
            className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-6 py-3 rounded-lg font-medium hover:from-indigo-700 hover:to-purple-700 transition-all inline-flex items-center gap-2"
          >
            <Plus className="w-5 h-5" />
            Create Job
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 pt-20 pb-8">
      <div className="max-w-6xl mx-auto px-4">
        <div className="flex gap-6">
          {/* Job Selection Sidebar */}
          <div className="w-72 shrink-0">
            <div className="bg-white rounded-2xl shadow-lg p-4 sticky top-24">
              <div className="flex items-center justify-between mb-4">
                <h2 className="font-semibold text-gray-900">Your Jobs</h2>
                <button
                  onClick={() => navigate('/recruiter/jobs/new')}
                  className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <Plus className="w-5 h-5 text-gray-600" />
                </button>
              </div>
              <div className="space-y-2">
                {safeJobs.map((job) => (
                  <button
                    key={job.id}
                    onClick={() => setSelectedJobId(job.id)}
                    className={cn(
                      "w-full text-left p-3 rounded-xl transition-all",
                      selectedJobId === job.id
                        ? "bg-indigo-50 border-2 border-indigo-200"
                        : "hover:bg-gray-50 border-2 border-transparent"
                    )}
                  >
                    <p className="font-medium text-gray-900 truncate">{job.title}</p>
                    <p className="text-sm text-gray-500 truncate">{job.company}</p>
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="flex-1">
            {isLoading ? (
              <div className="flex items-center justify-center py-20">
                <div className="text-center">
                  <Loader2 className="w-12 h-12 text-indigo-600 animate-spin mx-auto mb-4" />
                  <p className="text-gray-600">Loading candidates...</p>
                </div>
              </div>
            ) : safeCandidates.length === 0 ? (
              <div className="bg-white rounded-2xl shadow-xl p-8 text-center">
                <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <User className="w-8 h-8 text-gray-400" />
                </div>
                <h2 className="text-2xl font-bold text-gray-900 mb-2">No Candidates Yet</h2>
                <p className="text-gray-600 mb-6">
                  No candidates have applied or matched with this job yet.
                </p>
                <button
                  onClick={() => selectedJobId && fetchCandidates(selectedJobId)}
                  className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-6 py-3 rounded-lg font-medium hover:from-indigo-700 hover:to-purple-700 transition-all inline-flex items-center gap-2"
                >
                  <RefreshCw className="w-5 h-5" />
                  Refresh Candidates
                </button>
              </div>
            ) : (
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
                      <h2 className="text-2xl font-bold">{safeCurrentCandidate?.name}</h2>
                      {safeCurrentCandidate?.current_title && (
                        <p className="text-indigo-100 mt-1">{safeCurrentCandidate.current_title}</p>
                      )}
                    </div>
                    {safeCurrentCandidate?.match_score && (
                      <div className="bg-white/20 backdrop-blur-sm rounded-xl px-4 py-2 text-center">
                        <div className="flex items-center gap-1">
                          <Star className="w-5 h-5 fill-yellow-300 text-yellow-300" />
                          <span className="text-2xl font-bold">{safeCurrentCandidate.match_score}%</span>
                        </div>
                        <p className="text-xs text-indigo-100">Match Score</p>
                      </div>
                    )}
                  </div>
                </div>

                {/* Candidate Details */}
                <div className="p-6">
                  <div className="grid grid-cols-2 gap-6">
                    {/* Left Column */}
                    <div className="space-y-4">
                      {/* Contact Info */}
                      <div className="space-y-2">
                        <div className="flex items-center gap-2 text-gray-600">
                          <Mail className="w-5 h-5 text-gray-400" />
                          <span className="text-sm">{safeCurrentCandidate?.email}</span>
                        </div>
                        {safeCurrentCandidate?.phone && (
                          <div className="flex items-center gap-2 text-gray-600">
                            <Phone className="w-5 h-5 text-gray-400" />
                            <span className="text-sm">{safeCurrentCandidate.phone}</span>
                          </div>
                        )}
                        {safeCurrentCandidate?.location && (
                          <div className="flex items-center gap-2 text-gray-600">
                            <MapPin className="w-5 h-5 text-gray-400" />
                            <span className="text-sm">{safeCurrentCandidate.location}</span>
                          </div>
                        )}
                        <div className="flex items-center gap-2 text-gray-600">
                          <Briefcase className="w-5 h-5 text-gray-400" />
                          <span className="text-sm">{safeCurrentCandidate?.years_experience} years experience</span>
                        </div>
                        {safeCurrentCandidate?.education && (
                          <div className="flex items-center gap-2 text-gray-600">
                            <GraduationCap className="w-5 h-5 text-gray-400" />
                            <span className="text-sm">{safeCurrentCandidate.education}</span>
                          </div>
                        )}
                      </div>

                      {/* Summary */}
                      {safeCurrentCandidate?.summary && (
                        <div>
                          <h3 className="font-semibold text-gray-900 mb-2">Summary</h3>
                          <p className="text-gray-600 text-sm line-clamp-4">
                            {safeCurrentCandidate.summary}
                          </p>
                        </div>
                      )}

                      {/* Skills */}
                      <div>
                        <h3 className="font-semibold text-gray-900 mb-2">Skills</h3>
                        <div className="flex flex-wrap gap-2">
                          {Array.isArray(safeCurrentCandidate?.skills) &&
                            safeCurrentCandidate.skills.slice(0, 8).map((skill, idx) => (
                              <span
                                key={idx}
                                className="bg-indigo-50 text-indigo-700 px-3 py-1 rounded-full text-sm font-medium"
                              >
                                {skill}
                              </span>
                            ))}
                          {Array.isArray(safeCurrentCandidate?.skills) &&
                            safeCurrentCandidate.skills.length > 8 && (
                              <span className="bg-gray-100 text-gray-600 px-3 py-1 rounded-full text-sm">
                                +{safeCurrentCandidate.skills.length - 8} more
                              </span>
                            )}
                        </div>
                      </div>
                    </div>

                    {/* Right Column - Score Breakdown */}
                    <div>
                      <h3 className="font-semibold text-gray-900 mb-4">Score Breakdown</h3>
                      <div className="space-y-3">
                        {[
                          { label: 'Hard Skills', score: safeCurrentCandidate?.hard_skills_score, max: 40 },
                          { label: 'Experience', score: safeCurrentCandidate?.experience_score, max: 20 },
                          { label: 'Soft Skills', score: safeCurrentCandidate?.soft_skills_score, max: 15 },
                          { label: 'Prestige', score: safeCurrentCandidate?.prestige_score, max: 10 },
                          { label: 'Seniority Match', score: safeCurrentCandidate?.seniority_score, max: 10 },
                        ].map((item, idx) => (
                          <div key={idx}>
                            <div className="flex justify-between text-sm mb-1">
                              <span className="text-gray-600">{item.label}</span>
                              <span className="font-medium">{item.score ?? 0}/{item.max}</span>
                            </div>
                            <div className="w-full bg-gray-200 rounded-full h-2">
                              <div
                                className="bg-gradient-to-r from-indigo-500 to-purple-500 h-2 rounded-full transition-all"
                                style={{ width: `${((item.score ?? 0) / item.max) * 100}%` }}
                              />
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Action Buttons */}
                <div className="flex justify-between items-center p-6 border-t mt-4">
                  <button
                    onClick={() => handleSwipe('reject')}
                    className="bg-gray-100 text-gray-600 px-6 py-3 rounded-lg font-medium hover:bg-gray-200 transition-all inline-flex items-center gap-2"
                    disabled={isActioning}
                  >
                    <X className="w-5 h-5" />
                    Reject
                  </button>
                  <button
                    onClick={() => handleSwipe('shortlist')}
                    className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-6 py-3 rounded-lg font-medium hover:from-indigo-700 hover:to-purple-700 transition-all inline-flex items-center gap-2"
                    disabled={isActioning}
                  >
                    <Check className="w-5 h-5" />
                    Shortlist
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
