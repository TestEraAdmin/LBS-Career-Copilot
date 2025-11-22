/**
 * search_jobs Tool
 *
 * Search for job postings with filters
 */

import { getDataStore } from '../data/data-store.js';
import { filterJobs } from '../utils/filters.js';
import { rankJobs } from '../utils/rankers.js';
import type { JobSearchFilters } from '../utils/filters.js';

export interface SearchJobsInput {
  keywords?: string[];
  industries?: string[];
  job_types?: string[];
  locations?: string[];
  salary_min?: number;
  experience_level?: string;
  posted_within_days?: number;
  limit?: number;
  student_id?: string;
}

export async function searchJobs(input: SearchJobsInput): Promise<any> {
  const dataStore = getDataStore();
  const limit = input.limit || 10;

  // Get all jobs
  const allJobs = dataStore.getAllJobs();

  // Apply filters
  const filters: JobSearchFilters = {
    keywords: input.keywords,
    industries: input.industries,
    job_types: input.job_types,
    locations: input.locations,
    salary_min: input.salary_min,
    experience_level: input.experience_level,
    posted_within_days: input.posted_within_days,
  };

  const filteredJobs = filterJobs(allJobs, filters);

  // Get student profile for personalized ranking
  let studentProfile;
  if (input.student_id) {
    studentProfile = dataStore.getStudentById(input.student_id);
  }

  // Rank jobs by relevance
  const rankedJobs = rankJobs(filteredJobs, filters, studentProfile, limit);

  // Format results
  const results = rankedJobs.map(({ job, relevance_score, match_explanation }) => {
    // Get employer info
    const employer = dataStore.getEmployerById(job.employer_id);

    return {
      job_id: job.job_id,
      job_title: job.job_title,
      company_name: employer?.company_name || 'Unknown Company',
      location: job.location,
      location_type: job.location_type,
      job_type: job.job_type,
      salary_range: job.salary_range_min && job.salary_range_max
        ? `${job.currency} ${job.salary_range_min.toLocaleString()} - ${job.salary_range_max.toLocaleString()}`
        : 'Not specified',
      application_deadline: job.application_deadline,
      days_until_deadline: Math.floor(
        (new Date(job.application_deadline).getTime() - Date.now()) / (1000 * 60 * 60 * 24)
      ),
      experience_level: job.experience_level,
      num_openings: job.num_openings,
      relevance_score: Math.round(relevance_score * 10) / 10,
      match_explanation,
      posted_date: job.posted_date,
    };
  });

  // Suggested next actions
  const suggestedNextActions = [];
  if (results.length > 0) {
    suggestedNextActions.push('View detailed information: use get_job_details with job_id');
    suggestedNextActions.push('Save interesting jobs: use save_job');

    const urgentJobs = results.filter(r => r.days_until_deadline <= 7 && r.days_until_deadline > 0);
    if (urgentJobs.length > 0) {
      suggestedNextActions.push(`⚠️ ${urgentJobs.length} job(s) with deadline in next 7 days - apply soon!`);
    }
  } else {
    suggestedNextActions.push('Try broadening search criteria (remove filters, different keywords)');
    suggestedNextActions.push('Set up a job alert to be notified of new matching positions');
  }

  return {
    success: true,
    results,
    metadata: {
      total_count: filteredJobs.length,
      showing_count: results.length,
      filters_applied: filters,
      student_profile_used: !!studentProfile,
      suggested_next_actions: suggestedNextActions,
    },
  };
}

export const searchJobsToolDefinition = {
  name: 'search_jobs',
  description: 'Search for job postings with filters. Returns ranked results based on relevance to search criteria and student profile.',
  inputSchema: {
    type: 'object',
    properties: {
      keywords: {
        type: 'array',
        items: { type: 'string' },
        description: 'Keywords to search in job title and description (e.g., ["consulting", "strategy"])',
      },
      industries: {
        type: 'array',
        items: { type: 'string' },
        description: 'Industries to filter by (not currently used in filtering but planned)',
      },
      job_types: {
        type: 'array',
        items: { type: 'string' },
        description: 'Job types: full-time, part-time, internship, co-op, contract',
      },
      locations: {
        type: 'array',
        items: { type: 'string' },
        description: 'Locations to search (e.g., ["London", "New York", "San Francisco"])',
      },
      salary_min: {
        type: 'number',
        description: 'Minimum salary requirement',
      },
      experience_level: {
        type: 'string',
        description: 'Experience level: entry-level, mid-level, senior',
      },
      posted_within_days: {
        type: 'number',
        description: 'Only show jobs posted within this many days',
      },
      limit: {
        type: 'number',
        description: 'Maximum number of results to return (default: 10)',
      },
      student_id: {
        type: 'string',
        description: 'Student ID for personalized ranking (optional)',
      },
    },
  },
};
