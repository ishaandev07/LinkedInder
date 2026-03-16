import { cn, getScoreColor } from '../utils/constants';

interface ScoreCardProps {
  title: string;
  score: number;
  maxScore: number;
  description?: string;
  showPercentage?: boolean;
}

export function ScoreCard({ title, score, maxScore, description, showPercentage = false }: ScoreCardProps) {
  const percentage = (score / maxScore) * 100;
  const { color, bg } = getScoreColor(percentage);

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium text-gray-700">{title}</span>
        <span className={cn("font-bold", color)}>
          {showPercentage ? `${percentage.toFixed(0)}%` : `${score}/${maxScore}`}
        </span>
      </div>
      
      {/* Progress Bar */}
      <div className="w-full h-2 bg-gray-100 rounded-full overflow-hidden">
        <div
          className={cn("h-full rounded-full transition-all duration-500", bg)}
          style={{ width: `${Math.min(percentage, 100)}%` }}
        />
      </div>
      
      {description && (
        <p className="text-xs text-gray-500 mt-2">{description}</p>
      )}
    </div>
  );
}

interface ScoreBreakdownProps {
  scores: {
    hard_skill_score: number;
    soft_skill_score: number;
    experience_score: number;
    prestige_score: number;
    seniority_score: number;
    bonus_score: number;
    total_score: number;
  };
}

export function ScoreBreakdown({ scores }: ScoreBreakdownProps) {
  const breakdown = [
    { title: 'Hard Skills', score: scores.hard_skill_score, maxScore: 40, description: 'Technical skills match' },
    { title: 'Soft Skills', score: scores.soft_skill_score, maxScore: 15, description: 'Communication, leadership' },
    { title: 'Experience', score: scores.experience_score, maxScore: 20, description: 'Years of relevant experience' },
    { title: 'Company Prestige', score: scores.prestige_score, maxScore: 10, description: 'Previous employer tier' },
    { title: 'Seniority', score: scores.seniority_score, maxScore: 10, description: 'Level alignment' },
    { title: 'Bonus', score: scores.bonus_score, maxScore: 5, description: 'Education, certifications' },
  ];

  return (
    <div className="space-y-3">
      {/* Total Score */}
      <div className={cn(
        "p-4 rounded-lg text-center",
        getScoreColor(scores.total_score).bg
      )}>
        <div className="text-sm font-medium text-gray-600 mb-1">Total Match Score</div>
        <div className={cn("text-4xl font-bold", getScoreColor(scores.total_score).color)}>
          {scores.total_score.toFixed(0)}
        </div>
        <div className="text-sm text-gray-500">out of 100</div>
      </div>

      {/* Individual Scores */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {breakdown.map((item) => (
          <ScoreCard
            key={item.title}
            title={item.title}
            score={item.score}
            maxScore={item.maxScore}
            description={item.description}
          />
        ))}
      </div>
    </div>
  );
}

interface CircularScoreProps {
  score: number;
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
}

export function CircularScore({ score, size = 'md', showLabel = true }: CircularScoreProps) {
  const sizes = {
    sm: { width: 60, stroke: 4, fontSize: 'text-sm' },
    md: { width: 80, stroke: 6, fontSize: 'text-lg' },
    lg: { width: 120, stroke: 8, fontSize: 'text-2xl' },
  };

  const { width, stroke, fontSize } = sizes[size];
  const radius = (width - stroke) / 2;
  const circumference = radius * 2 * Math.PI;
  const offset = circumference - (score / 100) * circumference;
  const { color } = getScoreColor(score);

  return (
    <div className="flex flex-col items-center">
      <div className="relative" style={{ width, height: width }}>
        <svg className="transform -rotate-90" width={width} height={width}>
          {/* Background circle */}
          <circle
            cx={width / 2}
            cy={width / 2}
            r={radius}
            stroke="currentColor"
            strokeWidth={stroke}
            fill="none"
            className="text-gray-200"
          />
          {/* Progress circle */}
          <circle
            cx={width / 2}
            cy={width / 2}
            r={radius}
            stroke="currentColor"
            strokeWidth={stroke}
            fill="none"
            strokeLinecap="round"
            className={color}
            style={{
              strokeDasharray: circumference,
              strokeDashoffset: offset,
              transition: 'stroke-dashoffset 0.5s ease-in-out',
            }}
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className={cn("font-bold", fontSize, color)}>
            {score.toFixed(0)}
          </span>
        </div>
      </div>
      {showLabel && (
        <span className="text-sm text-gray-500 mt-1">Match Score</span>
      )}
    </div>
  );
}
