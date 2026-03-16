import { MapPin, Clock, DollarSign, ChevronRight } from 'lucide-react';
import { cn, getScoreColor, formatSalary } from '../utils/constants';

interface JobCardProps {
  job: {
    job_id?: number;
    id?: number;
    job_title?: string;
    title?: string;
    job_description?: string;
    description?: string;
    location: string | null;
    required_skills: string[];
    preferred_skills: string[];
    min_experience_years: number;
    max_experience_years?: number | null;
    seniority_level: string | null;
    salary_min?: number | null;
    salary_max?: number | null;
    total_score?: number;
    matched_skills?: string[];
    missing_skills?: string[];
  };
  showScore?: boolean;
  onClick?: () => void;
}

export function JobCard({ job, showScore = false, onClick }: JobCardProps) {
  const jobTitle = job.job_title || job.title;
  const jobDescription = job.job_description || job.description;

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
    <div
      onClick={onClick}
      className={cn(
        "bg-white rounded-lg shadow-md border border-gray-200 p-5 transition-all duration-200",
        onClick && "cursor-pointer hover:shadow-lg hover:border-indigo-300"
      )}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-3">
        <div className="flex-1">
          <h3 className="font-semibold text-lg text-gray-900 mb-1">{jobTitle}</h3>
          <div className="flex flex-wrap items-center gap-3 text-sm text-gray-500">
            {job.location && (
              <span className="flex items-center gap-1">
                <MapPin className="w-4 h-4" />
                {job.location}
              </span>
            )}
            <span className="flex items-center gap-1">
              <Clock className="w-4 h-4" />
              {job.min_experience_years}
              {job.max_experience_years ? `-${job.max_experience_years}` : '+'} years
            </span>
            {(job.salary_min || job.salary_max) && (
              <span className="flex items-center gap-1">
                <DollarSign className="w-4 h-4" />
                {formatSalary(job.salary_min || undefined, job.salary_max || undefined)}
              </span>
            )}
          </div>
        </div>
        
        {showScore && job.total_score !== undefined && (
          <div className={cn(
            "px-3 py-2 rounded-lg font-bold text-lg",
            getScoreColor(job.total_score).bg,
            getScoreColor(job.total_score).color
          )}>
            {job.total_score.toFixed(0)}%
          </div>
        )}
      </div>

      {/* Seniority Badge */}
      <div className="flex flex-wrap gap-2 mb-3">
        <span className={cn(
          "px-2 py-1 rounded-full text-xs font-medium capitalize",
          getSeniorityBadge(job.seniority_level)
        )}>
          {job.seniority_level || 'Mid-level'}
        </span>
      </div>

      {/* Description */}
      {jobDescription && (
        <p className="text-sm text-gray-600 mb-3 line-clamp-2">
          {jobDescription}
        </p>
      )}

      {/* Required Skills */}
      <div className="mb-3">
        <div className="text-xs font-medium text-gray-500 mb-1">Required Skills</div>
        <div className="flex flex-wrap gap-1">
          {job.required_skills.slice(0, 6).map((skill, idx) => (
            <span
              key={idx}
              className={cn(
                "px-2 py-0.5 rounded-full text-xs",
                job.matched_skills?.includes(skill)
                  ? "bg-green-100 text-green-700"
                  : "bg-gray-100 text-gray-600"
              )}
            >
              {skill}
            </span>
          ))}
          {job.required_skills.length > 6 && (
            <span className="px-2 py-0.5 rounded-full text-xs bg-gray-100 text-gray-600">
              +{job.required_skills.length - 6} more
            </span>
          )}
        </div>
      </div>

      {/* Preferred Skills */}
      {job.preferred_skills.length > 0 && (
        <div className="mb-3">
          <div className="text-xs font-medium text-gray-500 mb-1">Nice to Have</div>
          <div className="flex flex-wrap gap-1">
            {job.preferred_skills.slice(0, 4).map((skill, idx) => (
              <span
                key={idx}
                className="px-2 py-0.5 rounded-full text-xs bg-blue-50 text-blue-600"
              >
                {skill}
              </span>
            ))}
            {job.preferred_skills.length > 4 && (
              <span className="px-2 py-0.5 rounded-full text-xs bg-gray-100 text-gray-600">
                +{job.preferred_skills.length - 4} more
              </span>
            )}
          </div>
        </div>
      )}

      {/* Missing Skills (for candidate view) */}
      {showScore && job.missing_skills && job.missing_skills.length > 0 && (
        <div className="mb-3">
          <div className="text-xs font-medium text-gray-500 mb-1">Skills to Develop</div>
          <div className="flex flex-wrap gap-1">
            {job.missing_skills.slice(0, 3).map((skill, idx) => (
              <span
                key={idx}
                className="px-2 py-0.5 rounded-full text-xs bg-red-50 text-red-600"
              >
                {skill}
              </span>
            ))}
            {job.missing_skills.length > 3 && (
              <span className="px-2 py-0.5 rounded-full text-xs bg-gray-100 text-gray-600">
                +{job.missing_skills.length - 3} more
              </span>
            )}
          </div>
        </div>
      )}

      {/* View Details */}
      {onClick && (
        <div className="flex items-center justify-end text-indigo-600 text-sm font-medium">
          View Details
          <ChevronRight className="w-4 h-4 ml-1" />
        </div>
      )}
    </div>
  );
}
