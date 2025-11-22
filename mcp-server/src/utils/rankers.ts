/**
 * Ranking algorithms for jobs, employers, and events
 */

import type { Job, StudentProfile } from '../data/data-store.js';
import type { JobSearchFilters } from './filters.js';

export interface RankedJob {
  job: Job;
  relevance_score: number;
  match_explanation: string;
}

/**
 * Calculate relevance score for a job based on filters and student profile
 */
export function calculateJobRelevanceScore(
  job: Job,
  filters: JobSearchFilters,
  studentProfile?: StudentProfile
): number {
  let score = 0;

  const weights = {
    keyword_title: 15,
    keyword_description: 5,
    skills_match: 10,
    industry_match: 8,
    location_match: 6,
    job_type_match: 5,
    grad_year_match: 10,
    recency: 3,
  };

  // Keyword match in title (heavily weighted)
  if (filters.keywords && filters.keywords.length > 0) {
    const titleLower = job.job_title.toLowerCase();
    const titleMatches = filters.keywords.filter(kw =>
      titleLower.includes(kw.toLowerCase())
    );
    score += (titleMatches.length / filters.keywords.length) * weights.keyword_title;

    // Keyword match in description
    const descLower = job.description.toLowerCase();
    const descMatches = filters.keywords.filter(kw =>
      descLower.includes(kw.toLowerCase())
    );
    score += (descMatches.length / filters.keywords.length) * weights.keyword_description;
  }

  // Student profile matching
  if (studentProfile) {
    // Skills overlap
    if (studentProfile.skills.length > 0 && job.preferred_skills.length > 0) {
      const skillMatches = studentProfile.skills.filter(skill =>
        job.preferred_skills.some(prefSkill =>
          prefSkill.toLowerCase().includes(skill.toLowerCase()) ||
          skill.toLowerCase().includes(prefSkill.toLowerCase())
        )
      );
      const skillScore = (skillMatches.length / job.preferred_skills.length) * weights.skills_match;
      score += skillScore;
    }

    // Location preference match
    if (studentProfile.preferred_locations.length > 0) {
      const locationMatch = studentProfile.preferred_locations.some(loc =>
        job.location.toLowerCase().includes(loc.toLowerCase())
      );
      if (locationMatch) {
        score += weights.location_match;
      }
    }

    // Graduation year compatibility
    if (job.required_grad_years.includes(studentProfile.expected_grad_year)) {
      score += weights.grad_year_match;
    }
  }

  // Job type match
  if (filters.job_types && filters.job_types.includes(job.job_type)) {
    score += weights.job_type_match;
  }

  // Recency bonus (jobs posted in last 30 days)
  const daysSincePosted = Math.floor(
    (Date.now() - new Date(job.posted_date).getTime()) / (1000 * 60 * 60 * 24)
  );
  if (daysSincePosted <= 30) {
    score += ((30 - daysSincePosted) / 30) * weights.recency;
  }

  return score;
}

/**
 * Generate match explanation for a job
 */
export function generateJobMatchExplanation(
  job: Job,
  filters: JobSearchFilters,
  studentProfile?: StudentProfile
): string {
  const reasons: string[] = [];

  // Keyword matches
  if (filters.keywords && filters.keywords.length > 0) {
    const titleLower = job.job_title.toLowerCase();
    const matchedKeywords = filters.keywords.filter(kw =>
      titleLower.includes(kw.toLowerCase())
    );
    if (matchedKeywords.length > 0) {
      reasons.push(`Matches keywords: ${matchedKeywords.join(', ')}`);
    }
  }

  // Student profile matches
  if (studentProfile) {
    // Skills
    const skillMatches = studentProfile.skills.filter(skill =>
      job.preferred_skills.some(prefSkill =>
        prefSkill.toLowerCase().includes(skill.toLowerCase()) ||
        skill.toLowerCase().includes(prefSkill.toLowerCase())
      )
    );
    if (skillMatches.length > 0) {
      reasons.push(`Your skills: ${skillMatches.slice(0, 3).join(', ')}`);
    }

    // Location
    const locationMatch = studentProfile.preferred_locations.some(loc =>
      job.location.toLowerCase().includes(loc.toLowerCase())
    );
    if (locationMatch) {
      reasons.push('Preferred location');
    }

    // Graduation year
    if (job.required_grad_years.includes(studentProfile.expected_grad_year)) {
      reasons.push(`Class of ${studentProfile.expected_grad_year}`);
    }
  }

  // Deadline urgency
  const deadline = new Date(job.application_deadline);
  const daysUntilDeadline = Math.floor(
    (deadline.getTime() - Date.now()) / (1000 * 60 * 60 * 24)
  );
  if (daysUntilDeadline <= 7 && daysUntilDeadline > 0) {
    reasons.push(`⚠️ Deadline in ${daysUntilDeadline} days`);
  }

  return reasons.length > 0 ? reasons.join(' • ') : 'General match';
}

/**
 * Rank jobs by relevance
 */
export function rankJobs(
  jobs: Job[],
  filters: JobSearchFilters,
  studentProfile?: StudentProfile,
  limit: number = 10
): RankedJob[] {
  const ranked = jobs.map(job => ({
    job,
    relevance_score: calculateJobRelevanceScore(job, filters, studentProfile),
    match_explanation: generateJobMatchExplanation(job, filters, studentProfile),
  }));

  // Sort by relevance score descending
  ranked.sort((a, b) => b.relevance_score - a.relevance_score);

  // Return top results
  return ranked.slice(0, limit);
}
