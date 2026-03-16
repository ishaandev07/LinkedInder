import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  ArrowLeft, 
  User,
  MapPin,
  Briefcase,
  GraduationCap,
  Star,
  Loader2,
  Mail,
  Phone,
  Download,
  Check,
  X,
  Filter,
  SortAsc,
  SortDesc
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
  cv_url?: string;
  match_score: number;
  hard_skills_score: number;
  soft_skills_score: number;
  experience_score: number;
  prestige_score: number;
  seniority_score: number;
  status: 'pending' | 'shortlisted' | 'rejected';
}

interface Job {
  id: number;
  title: string;
  company: string;
  required_skills: string[];
}

type SortKey = 'match_score' | 'name' | 'years_experience';
type SortOrder = 'asc' | 'desc';

export function JobMatches() {
  const { jobId } = useParams<{ jobId: string }>();
  const navigate = useNavigate();
  
  const [job, setJob] = useState<Job | null>(null);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [filteredCandidates, setFilteredCandidates] = useState<Candidate[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedCandidate, setSelectedCandidate] = useState<Candidate | null>(null);
  
  // Filters
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const [minScore, setMinScore] = useState<number>(0);
  const [sortKey, setSortKey] = useState<SortKey>('match_score');
  const [sortOrder, setSortOrder] = useState<SortOrder>('desc');

  const fetchData = useCallback(async () => {
    if (!jobId) return;
    
    try {
      setIsLoading(true);
      const [jobRes, candidatesRes] = await Promise.all([
        api.get(`/jobs/${jobId}`),
        api.get(`/jobs/${jobId}/all-candidates`)
      ]);
      
      setJob(jobRes.data);
      setCandidates(candidatesRes.data);
    } catch (err) {
      console.error('Failed to fetch data:', err);
    } finally {
      setIsLoading(false);
    }
  }, [jobId]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    let filtered = [...candidates];
    
    // Apply status filter
    if (statusFilter !== 'all') {
      filtered = filtered.filter(c => c.status === statusFilter);
    }
    
    // Apply min score filter
    filtered = filtered.filter(c => c.match_score >= minScore);
    
    // Apply sorting
    filtered.sort((a, b) => {
      let aVal = a[sortKey];
      let bVal = b[sortKey];
      
      if (typeof aVal === 'string') {
        aVal = aVal.toLowerCase();
        bVal = (bVal as string).toLowerCase();
      }
      
      if (sortOrder === 'asc') {
        return aVal < bVal ? -1 : aVal > bVal ? 1 : 0;
      } else {
        return aVal > bVal ? -1 : aVal < bVal ? 1 : 0;
      }
    });
    
    setFilteredCandidates(filtered);
  }, [candidates, statusFilter, minScore, sortKey, sortOrder]);

  const handleAction = async (candidateId: number, action: 'shortlist' | 'reject') => {
    if (!jobId) return;
    
    try {
      await api.post(`/jobs/${jobId}/candidates/${candidateId}/${action}`);
      setCandidates(prev => 
        prev.map(c => 
          c.id === candidateId 
            ? { ...c, status: action === 'shortlist' ? 'shortlisted' : 'rejected' }
            : c
        )
      );
    } catch (err) {
      console.error('Failed to update candidate:', err);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'shortlisted':
        return <span className="bg-green-100 text-green-700 px-2 py-1 rounded-full text-xs font-medium">Shortlisted</span>;
      case 'rejected':
        return <span className="bg-red-100 text-red-700 px-2 py-1 rounded-full text-xs font-medium">Rejected</span>;
      default:
        return <span className="bg-gray-100 text-gray-700 px-2 py-1 rounded-full text-xs font-medium">Pending</span>;
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 75) return 'text-green-600';
    if (score >= 50) return 'text-yellow-600';
    return 'text-red-600';
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="w-12 h-12 text-indigo-600 animate-spin mx-auto mb-4" />
          <p className="text-gray-600">Loading candidates...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 pt-20 pb-8">
      <div className="max-w-7xl mx-auto px-4">
        {/* Header */}
        <div className="mb-6">
          <button
            onClick={() => navigate(-1)}
            className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-4"
          >
            <ArrowLeft className="w-5 h-5" />
            Back to Dashboard
          </button>
          
          {job && (
            <div>
              <h1 className="text-3xl font-bold text-gray-900">{job.title}</h1>
              <p className="text-gray-600">{job.company}</p>
            </div>
          )}
        </div>

        {/* Filters */}
        <div className="bg-white rounded-xl shadow-lg p-4 mb-6">
          <div className="flex flex-wrap items-center gap-4">
            <div className="flex items-center gap-2">
              <Filter className="w-5 h-5 text-gray-400" />
              <span className="text-sm font-medium text-gray-700">Filters:</span>
            </div>
            
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            >
              <option value="all">All Status</option>
              <option value="pending">Pending</option>
              <option value="shortlisted">Shortlisted</option>
              <option value="rejected">Rejected</option>
            </select>
            
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-600">Min Score:</span>
              <input
                type="number"
                min="0"
                max="100"
                value={minScore}
                onChange={(e) => setMinScore(parseInt(e.target.value) || 0)}
                className="w-20 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              />
            </div>
            
            <div className="flex items-center gap-2 ml-auto">
              <span className="text-sm text-gray-600">Sort by:</span>
              <select
                value={sortKey}
                onChange={(e) => setSortKey(e.target.value as SortKey)}
                className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              >
                <option value="match_score">Match Score</option>
                <option value="name">Name</option>
                <option value="years_experience">Experience</option>
              </select>
              <button
                onClick={() => setSortOrder(prev => prev === 'asc' ? 'desc' : 'asc')}
                className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              >
                {sortOrder === 'desc' ? (
                  <SortDesc className="w-5 h-5 text-gray-600" />
                ) : (
                  <SortAsc className="w-5 h-5 text-gray-600" />
                )}
              </button>
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="flex gap-6">
          {/* Candidates List */}
          <div className="flex-1">
            <div className="bg-white rounded-xl shadow-lg overflow-hidden">
              <div className="p-4 border-b border-gray-200">
                <h2 className="font-semibold text-gray-900">
                  {filteredCandidates.length} Candidates
                </h2>
              </div>
              
              <div className="divide-y divide-gray-100">
                {filteredCandidates.length === 0 ? (
                  <div className="p-8 text-center">
                    <User className="w-12 h-12 text-gray-300 mx-auto mb-4" />
                    <p className="text-gray-500">No candidates match your filters</p>
                  </div>
                ) : (
                  filteredCandidates.map((candidate) => (
                    <div
                      key={candidate.id}
                      onClick={() => setSelectedCandidate(candidate)}
                      className={cn(
                        "p-4 cursor-pointer hover:bg-gray-50 transition-colors",
                        selectedCandidate?.id === candidate.id && "bg-indigo-50"
                      )}
                    >
                      <div className="flex items-center gap-4">
                        <div className="w-12 h-12 bg-gradient-to-br from-indigo-400 to-purple-400 rounded-full flex items-center justify-center text-white font-bold">
                          {candidate.name.charAt(0)}
                        </div>
                        
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <h3 className="font-semibold text-gray-900 truncate">{candidate.name}</h3>
                            {getStatusBadge(candidate.status)}
                          </div>
                          <p className="text-sm text-gray-500 truncate">
                            {candidate.current_title || 'No title'} • {candidate.years_experience}y exp
                          </p>
                        </div>
                        
                        <div className="text-right">
                          <div className={cn("text-2xl font-bold", getScoreColor(candidate.match_score))}>
                            {candidate.match_score}%
                          </div>
                          <p className="text-xs text-gray-500">match</p>
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>

          {/* Candidate Detail Panel */}
          <div className="w-96 shrink-0">
            {selectedCandidate ? (
              <div className="bg-white rounded-xl shadow-lg overflow-hidden sticky top-24">
                {/* Header */}
                <div className="bg-gradient-to-r from-indigo-600 to-purple-600 p-6 text-white">
                  <div className="flex items-start justify-between">
                    <div>
                      <h2 className="text-xl font-bold">{selectedCandidate.name}</h2>
                      <p className="text-indigo-100">{selectedCandidate.current_title}</p>
                    </div>
                    <div className="bg-white/20 backdrop-blur-sm rounded-xl px-3 py-2 text-center">
                      <div className="flex items-center gap-1">
                        <Star className="w-4 h-4 fill-yellow-300 text-yellow-300" />
                        <span className="font-bold">{selectedCandidate.match_score}%</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Details */}
                <div className="p-6 space-y-4">
                  {/* Contact */}
                  <div className="space-y-2">
                    <div className="flex items-center gap-2 text-gray-600">
                      <Mail className="w-4 h-4 text-gray-400" />
                      <span className="text-sm">{selectedCandidate.email}</span>
                    </div>
                    {selectedCandidate.phone && (
                      <div className="flex items-center gap-2 text-gray-600">
                        <Phone className="w-4 h-4 text-gray-400" />
                        <span className="text-sm">{selectedCandidate.phone}</span>
                      </div>
                    )}
                    {selectedCandidate.location && (
                      <div className="flex items-center gap-2 text-gray-600">
                        <MapPin className="w-4 h-4 text-gray-400" />
                        <span className="text-sm">{selectedCandidate.location}</span>
                      </div>
                    )}
                    <div className="flex items-center gap-2 text-gray-600">
                      <Briefcase className="w-4 h-4 text-gray-400" />
                      <span className="text-sm">{selectedCandidate.years_experience} years</span>
                    </div>
                    {selectedCandidate.education && (
                      <div className="flex items-center gap-2 text-gray-600">
                        <GraduationCap className="w-4 h-4 text-gray-400" />
                        <span className="text-sm">{selectedCandidate.education}</span>
                      </div>
                    )}
                  </div>

                  {/* Score Breakdown */}
                  <div>
                    <h3 className="font-semibold text-gray-900 mb-3">Score Breakdown</h3>
                    <div className="space-y-2">
                      {[
                        { label: 'Hard Skills', score: selectedCandidate.hard_skills_score, max: 40 },
                        { label: 'Experience', score: selectedCandidate.experience_score, max: 20 },
                        { label: 'Soft Skills', score: selectedCandidate.soft_skills_score, max: 15 },
                        { label: 'Prestige', score: selectedCandidate.prestige_score, max: 10 },
                        { label: 'Seniority', score: selectedCandidate.seniority_score, max: 10 },
                      ].map((item, idx) => (
                        <div key={idx}>
                          <div className="flex justify-between text-xs mb-1">
                            <span className="text-gray-600">{item.label}</span>
                            <span className="font-medium">{item.score}/{item.max}</span>
                          </div>
                          <div className="w-full bg-gray-200 rounded-full h-1.5">
                            <div 
                              className="bg-indigo-600 h-1.5 rounded-full"
                              style={{ width: `${(item.score / item.max) * 100}%` }}
                            />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Skills */}
                  <div>
                    <h3 className="font-semibold text-gray-900 mb-2">Skills</h3>
                    <div className="flex flex-wrap gap-1">
                      {selectedCandidate.skills.slice(0, 10).map((skill, idx) => (
                        <span 
                          key={idx}
                          className={cn(
                            "px-2 py-0.5 rounded-full text-xs font-medium",
                            job?.required_skills.some(s => 
                              s.toLowerCase() === skill.toLowerCase()
                            )
                              ? "bg-green-100 text-green-700"
                              : "bg-gray-100 text-gray-600"
                          )}
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Actions */}
                  {selectedCandidate.status === 'pending' && (
                    <div className="flex gap-2 pt-4 border-t border-gray-200">
                      <button
                        onClick={() => handleAction(selectedCandidate.id, 'reject')}
                        className="flex-1 px-4 py-2 border border-red-300 text-red-600 rounded-lg hover:bg-red-50 transition-colors flex items-center justify-center gap-2"
                      >
                        <X className="w-4 h-4" />
                        Reject
                      </button>
                      <button
                        onClick={() => handleAction(selectedCandidate.id, 'shortlist')}
                        className="flex-1 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors flex items-center justify-center gap-2"
                      >
                        <Check className="w-4 h-4" />
                        Shortlist
                      </button>
                    </div>
                  )}

                  {selectedCandidate.cv_url && (
                    <a
                      href={selectedCandidate.cv_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="block w-full text-center px-4 py-2 border border-indigo-300 text-indigo-600 rounded-lg hover:bg-indigo-50 transition-colors"
                    >
                      <Download className="w-4 h-4 inline mr-2" />
                      Download CV
                    </a>
                  )}
                </div>
              </div>
            ) : (
              <div className="bg-white rounded-xl shadow-lg p-8 text-center">
                <User className="w-12 h-12 text-gray-300 mx-auto mb-4" />
                <p className="text-gray-500">Select a candidate to view details</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
