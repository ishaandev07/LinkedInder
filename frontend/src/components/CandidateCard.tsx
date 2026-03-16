import { useState } from 'react';
import { User, MapPin, Briefcase, ChevronDown, ChevronUp, Star, Check, X } from 'lucide-react';
import { cn } from '../utils/constants';

interface CandidateCardProps {
  candidate: {
    candidate_id: number;
    candidate_name: string | null;
    candidate_email: string | null;
    candidate_location: string | null;
    seniority_level: string | null;
    experience_years: number;
    hard_skills: string[];
    soft_skills: string[];
    total_score: number;
    hard_skill_score: number;
    soft_skill_score: number;
    experience_score: number;
    prestige_score: number;
    seniority_score: number;
    bonus_score: number;
    matched_skills: string[];
    missing_skills: string[];
    is_shortlisted: boolean;
    rank: number;
  };
  onShortlist?: (candidateId: number, shortlist: boolean) => void;
  onViewProfile?: (candidateId: number) => void;
}

export function CandidateCard({ candidate, onShortlist, onViewProfile }: CandidateCardProps) {
  const [expanded, setExpanded] = useState(false);

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600 bg-green-100';
    if (score >= 60) return 'text-yellow-600 bg-yellow-100';
    if (score >= 40) return 'text-orange-600 bg-orange-100';
    return 'text-red-600 bg-red-100';
  };

  const getSeniorityBadge = (level: string | null) => {
    const colors: Record<string, string> = {
      junior: 'bg-blue-100 text-blue-700',
      mid: 'bg-purple-100 text-purple-700',
      senior: 'bg-green-100 text-green-700',
      lead: 'bg-orange-100 text-orange-700',
      executive: 'bg-red-100 text-red-700',
    };
    return colors[level || 'mid'] || 'bg-gray-100 text-gray-700';
  };

  return (
    <div className={cn(
      "bg-white rounded-lg shadow-md border transition-all duration-200",
      candidate.is_shortlisted ? "border-green-400 ring-2 ring-green-100" : "border-gray-200",
      "hover:shadow-lg"
    )}>
      <div className="p-4">
        {/* Header */}
        <div className="flex items-start justify-between mb-3">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center">
              <User className="w-6 h-6 text-white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="font-semibold text-gray-900">
                  {candidate.candidate_name || 'Anonymous Candidate'}
                </h3>
                <span className="text-sm text-gray-500">#{candidate.rank}</span>
              </div>
              {candidate.candidate_location && (
                <div className="flex items-center gap-1 text-sm text-gray-500">
                  <MapPin className="w-3 h-3" />
                  {candidate.candidate_location}
                </div>
              )}
            </div>
          </div>
          
          {/* Score Badge */}
          <div className={cn(
            "px-3 py-2 rounded-lg font-bold text-lg",
            getScoreColor(candidate.total_score)
          )}>
            {candidate.total_score.toFixed(0)}
          </div>
        </div>

        {/* Quick Info */}
        <div className="flex flex-wrap gap-2 mb-3">
          <span className={cn(
            "px-2 py-1 rounded-full text-xs font-medium",
            getSeniorityBadge(candidate.seniority_level)
          )}>
            {candidate.seniority_level || 'Mid-level'}
          </span>
          <span className="flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700">
            <Briefcase className="w-3 h-3" />
            {candidate.experience_years} years
          </span>
          {candidate.is_shortlisted && (
            <span className="flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-700">
              <Star className="w-3 h-3 fill-current" />
              Shortlisted
            </span>
          )}
        </div>

        {/* Matched Skills */}
        <div className="mb-3">
          <div className="text-xs font-medium text-gray-500 mb-1">Matched Skills</div>
          <div className="flex flex-wrap gap-1">
            {candidate.matched_skills.slice(0, 5).map((skill, idx) => (
              <span key={idx} className="px-2 py-0.5 rounded-full text-xs bg-green-100 text-green-700 flex items-center gap-1">
                <Check className="w-3 h-3" />
                {skill}
              </span>
            ))}
            {candidate.matched_skills.length > 5 && (
              <span className="px-2 py-0.5 rounded-full text-xs bg-gray-100 text-gray-600">
                +{candidate.matched_skills.length - 5} more
              </span>
            )}
          </div>
        </div>

        {/* Missing Skills */}
        {candidate.missing_skills.length > 0 && (
          <div className="mb-3">
            <div className="text-xs font-medium text-gray-500 mb-1">Missing Skills</div>
            <div className="flex flex-wrap gap-1">
              {candidate.missing_skills.slice(0, 3).map((skill, idx) => (
                <span key={idx} className="px-2 py-0.5 rounded-full text-xs bg-red-50 text-red-600 flex items-center gap-1">
                  <X className="w-3 h-3" />
                  {skill}
                </span>
              ))}
              {candidate.missing_skills.length > 3 && (
                <span className="px-2 py-0.5 rounded-full text-xs bg-gray-100 text-gray-600">
                  +{candidate.missing_skills.length - 3} more
                </span>
              )}
            </div>
          </div>
        )}

        {/* Expandable Details */}
        <button
          onClick={() => setExpanded(!expanded)}
          className="flex items-center gap-1 text-sm text-indigo-600 hover:text-indigo-800"
        >
          {expanded ? (
            <>
              <ChevronUp className="w-4 h-4" />
              Hide Details
            </>
          ) : (
            <>
              <ChevronDown className="w-4 h-4" />
              View Score Breakdown
            </>
          )}
        </button>

        {expanded && (
          <div className="mt-3 pt-3 border-t border-gray-100">
            <div className="grid grid-cols-2 gap-2 text-sm">
              <div className="flex justify-between p-2 bg-gray-50 rounded">
                <span className="text-gray-600">Hard Skills</span>
                <span className="font-medium">{candidate.hard_skill_score}/40</span>
              </div>
              <div className="flex justify-between p-2 bg-gray-50 rounded">
                <span className="text-gray-600">Soft Skills</span>
                <span className="font-medium">{candidate.soft_skill_score}/15</span>
              </div>
              <div className="flex justify-between p-2 bg-gray-50 rounded">
                <span className="text-gray-600">Experience</span>
                <span className="font-medium">{candidate.experience_score}/20</span>
              </div>
              <div className="flex justify-between p-2 bg-gray-50 rounded">
                <span className="text-gray-600">Prestige</span>
                <span className="font-medium">{candidate.prestige_score}/10</span>
              </div>
              <div className="flex justify-between p-2 bg-gray-50 rounded">
                <span className="text-gray-600">Seniority</span>
                <span className="font-medium">{candidate.seniority_score}/10</span>
              </div>
              <div className="flex justify-between p-2 bg-gray-50 rounded">
                <span className="text-gray-600">Bonus</span>
                <span className="font-medium">{candidate.bonus_score}/5</span>
              </div>
            </div>
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-2 mt-4">
          <button
            onClick={() => onViewProfile?.(candidate.candidate_id)}
            className="flex-1 px-3 py-2 text-sm font-medium text-indigo-600 bg-indigo-50 rounded-lg hover:bg-indigo-100 transition-colors"
          >
            View Profile
          </button>
          <button
            onClick={() => onShortlist?.(candidate.candidate_id, !candidate.is_shortlisted)}
            className={cn(
              "flex-1 px-3 py-2 text-sm font-medium rounded-lg transition-colors",
              candidate.is_shortlisted
                ? "text-gray-600 bg-gray-100 hover:bg-gray-200"
                : "text-white bg-green-600 hover:bg-green-700"
            )}
          >
            {candidate.is_shortlisted ? 'Remove from Shortlist' : 'Shortlist'}
          </button>
        </div>
      </div>
    </div>
  );
}
